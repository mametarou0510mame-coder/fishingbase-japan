# 投稿の関所（2026-12-11 オーナー指示「ダブりは確実にないように」）
#
# Instagram・YouTube に投稿する処理は、API を呼ぶ直前に必ずここを通す（reels.ig_reel・reels.yt_short・
# video_post.post_instagram / post_youtube・ig_images.publish・ig_carousel・ig_single・post.post_instagram・yt_long の長尺）。
#
# 1. 内容キー（題材）で止める：data/sns/posted.json に「同じプラットフォーム・同じ内容キー」があれば出さない。
#    内容キーは題材ごと（trivia-<id>・guide-<slug>・jikan-<日付>・short-cg-<slug> など）。リールとカルーセルで同じ題材なら同じキー。
# 2. 本物のアカウントで止める：Instagram は最近50件のキャプションの1行目（過去60日）、YouTube は自チャンネルの最近の動画
#    （予約中も含む）のタイトルと同じなら出さない（記録がずれていても止まるように）。
# 3. 投稿の前に「投稿中」と記録して main に書きこんでから投稿し、終わったら「済み」にする（同時に2つ動いても二重にならないように）。
#    GitHub Actions では GitHub の API（contents）で直接書く（sha がずれたら読み直してもう一度確かめる）。手元では data/sns/posted.json を書く。
# 4. POST_DEADLINE（ISO 時刻）を過ぎていたら出さない（遅れた回を翌日に出さない）。
# 止めたときは ::warning:: を出すだけ（失敗にはしない）。
#
#   python scripts/sns/dedupe.py import          … 今までの記録（reels-log・ig-images・video-posts・long-posts・ig-yt-promo）を posted.json に取りこむ
#   python scripts/sns/dedupe.py audit [out.json] … 本物のアカウントの最近50件で、同じ内容が2つ以上ないか調べる
#   python scripts/sns/dedupe.py check <platform> <key>[,<key>…]  … 出してよいか（0=出せる 1=止まる）
import base64, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
PATH = "data/sns/posted.json"
STALE = timedelta(hours=3)  # 「投稿中」のまま止まった記録は、これより古ければ本物のアカウントの確認に任せる
IG_DAYS = 60
_live = {}


def now():
    s = os.environ.get("DEDUPE_NOW", "").strip()  # テスト用
    return datetime.fromisoformat(s).astimezone(JST) if s else datetime.now(JST)


def warn(msg):
    print(f"::warning::[関所] {msg}", flush=True)


def first_line(text):
    for ln in (text or "").splitlines():
        ln = re.sub(r"\s+", " ", ln).strip()
        if ln:
            return ln
    return ""


def line_key(text):
    return "line-" + hashlib.sha1(first_line(text).encode("utf-8")).hexdigest()[:12]


# ---------- 内容キー ----------
def jikan_keys(dates):
    return [f"jikan-{d}" for d in dates]


def legacy_reel_keys(slot, key, at=""):
    """reels-log.json の slot・key から内容キー"""
    m = re.search(r"(\d{4}-\d{2}-\d{2})$", key or "")
    if slot in ("spots", "tomorrow") and m:
        return jikan_keys([m.group(1)])
    if slot == "weekend" and m:  # 金曜に出した週末版：土・日
        d = date.fromisoformat(m.group(1))
        if d.weekday() == 4:
            return jikan_keys([(d + timedelta(days=1)).isoformat(), (d + timedelta(days=2)).isoformat()])
        return jikan_keys([x.isoformat() for x in (d, d + timedelta(days=1))])
    if slot == "deals" and m:
        return [f"deals-{m.group(1)}"]
    return [key]


# ---------- 記録の読み書き ----------
def _remote():
    """GitHub Actions のときは GitHub の API で main の posted.json を読み書きする"""
    if os.environ.get("DEDUPE_LOCAL") == "1":
        return None
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if os.environ.get("GITHUB_ACTIONS") == "true" and tok and repo:
        return repo, tok
    if os.environ.get("GITHUB_ACTIONS") == "true":
        warn("GITHUB_TOKEN が無いので、投稿中の記録はこの実行の中だけです（同時に動く別の実行とは本物のアカウントの確認で防ぎます）")
    return None


def _gh(method, url, tok, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "User-Agent": "tsuredoki-dedupe"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def load():
    """(記録, sha)"""
    rm = _remote()
    if rm:
        repo, tok = rm
        try:
            r = _gh("GET", f"https://api.github.com/repos/{repo}/contents/{PATH}?ref=main", tok)
            raw = base64.b64decode(r["content"]).decode("utf-8") if r.get("content") else None
            if raw is None:  # 1MB を超えたとき
                r2 = urllib.request.Request(r["download_url"], headers={"Authorization": f"Bearer {tok}"})
                raw = urllib.request.urlopen(r2, timeout=60).read().decode("utf-8")
            return json.loads(raw), r["sha"]
        except urllib.error.HTTPError as e:
            if e.code != 404:
                warn(f"GitHub から記録を読めませんでした（HTTP {e.code}）。手元の記録で確かめます")
                os.environ["DEDUPE_LOCAL"] = "1"
                return load()
            return {"posts": []}, None
        except Exception as e:
            warn(f"GitHub から記録を読めませんでした（{str(e)[:120]}）。手元の記録で確かめます")
            os.environ["DEDUPE_LOCAL"] = "1"
            return load()
    try:
        return json.load(open(PATH, encoding="utf-8")), None
    except FileNotFoundError:
        return {"posts": []}, None


def save(rec, sha, msg):
    """書けたら True。sha がずれていたら False（読み直してもう一度）"""
    text = json.dumps(rec, ensure_ascii=False, indent=1) + "\n"
    rm = _remote()
    if rm:
        repo, tok = rm
        body = {"message": msg, "content": base64.b64encode(text.encode("utf-8")).decode(), "branch": "main",
                "committer": {"name": "github-actions[bot]", "email": "41898283+github-actions[bot]@users.noreply.github.com"}}
        if sha:
            body["sha"] = sha
        try:
            _gh("PUT", f"https://api.github.com/repos/{repo}/contents/{PATH}", tok, body)
        except urllib.error.HTTPError as e:
            if e.code in (409, 422):
                return False
            warn(f"GitHub に記録を書けませんでした（HTTP {e.code}。workflow の permissions: contents: write を確かめてください）。手元の記録だけにします")
            os.environ["DEDUPE_LOCAL"] = "1"
            return save(rec, None, msg)
        # 手元の posted.json は変えない（後の手順の git pull でぶつからないように）
        return True
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8") as f:
        f.write(text)
    return True


def used(platform, rec=None):
    """そのプラットフォームで使った（または投稿中の）内容キー"""
    rec = rec if rec is not None else load()[0]
    out = set()
    for p in rec.get("posts", []):
        if p.get("platform") == platform and p.get("state") in ("done", "posting", "cancelled"):
            out.update(p.get("keys", []))
    return out


def _conflict(rec, platform, keys):
    t = now()
    for p in rec.get("posts", []):
        if p.get("platform") != platform or not set(p.get("keys", [])) & set(keys):
            continue
        if p.get("state") in ("done", "cancelled"):
            return p
        if p.get("state") == "posting":
            try:
                age = t - datetime.fromisoformat(p["at"])
            except Exception:
                age = timedelta(0)
            if age < STALE:
                return p
    return None


# ---------- 本物のアカウント ----------
def _http_json(url, data=None, headers=None):
    body = urllib.parse.urlencode(data).encode() if isinstance(data, dict) else data
    req = urllib.request.Request(url, data=body, headers=headers or {})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def _clean(v):
    return (v or "").strip().strip('"').strip("'").strip()


def ig_recent(limit=50):
    """[(1行目, timestamp, id, caption)]。読めなければ None"""
    if "instagram" in _live:
        return _live["instagram"]
    uid, tok = _clean(os.environ.get("IG_USER_ID")), _clean(os.environ.get("IG_TOKEN"))
    if tok.lower().startswith("bearer "):
        tok = tok[7:].strip()
    if os.environ.get("DEDUPE_LIVE") == "0" or not uid or not tok:
        _live["instagram"] = None
        return None
    try:
        r = _http_json(f"https://graph.facebook.com/v21.0/{uid}/media?fields=caption,timestamp,media_type,permalink&limit={limit}&access_token={tok}")
        _live["instagram"] = [(first_line(x.get("caption", "")), x.get("timestamp", ""), x.get("id"), x.get("caption", ""), x.get("media_type", ""), x.get("permalink", "")) for x in r.get("data", [])]
    except Exception as e:
        warn(f"Instagram の最近の投稿を読めませんでした（記録だけで確かめます）: {str(e)[:200]}")
        _live["instagram"] = None
    return _live["instagram"]


def yt_token():
    cid, csec, rtok = (_clean(os.environ.get(k)) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    if not (cid and csec and rtok):
        return None
    return _http_json("https://oauth2.googleapis.com/token", {"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"})["access_token"]


def yt_recent(limit=50):
    """[(タイトル, 公開/予約の時刻, videoId, 状態)]（予約中・非公開も含む）。読めなければ None"""
    if "youtube" in _live:
        return _live["youtube"]
    if os.environ.get("DEDUPE_LIVE") == "0":
        _live["youtube"] = None
        return None
    try:
        tok = yt_token()
        if not tok:
            _live["youtube"] = None
            return None
        H = {"Authorization": f"Bearer {tok}"}
        up = _http_json("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true", headers=H)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        # アップロードの再生リストは日付順とはかぎらない（予約中・非公開が先に来ることがある）ので、200件読んで新しい順にならべる
        ids, page = [], ""
        for _ in range(4):
            r = _http_json(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={up}{page}", headers=H)
            ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
            if not r.get("nextPageToken"):
                break
            page = f"&pageToken={r['nextPageToken']}"
        out = []
        for k in range(0, len(ids), 50):
            vs = _http_json(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id={','.join(ids[k:k + 50])}", headers=H).get("items", [])
            for v in vs:
                st = v.get("status", {})
                out.append((v["snippet"]["title"].strip(), st.get("publishAt") or v["snippet"].get("publishedAt", ""), v["id"], st.get("privacyStatus", ""), v["snippet"].get("publishedAt", "")))
        out.sort(key=lambda x: x[4], reverse=True)  # 上げた日時の新しい順
        _live["youtube"] = [x[:4] for x in out]
    except Exception as e:
        warn(f"YouTube の最近の動画を読めませんでした（記録だけで確かめます）: {str(e)[:200]}")
        _live["youtube"] = None
    return _live["youtube"]


def live_dup(platform, text):
    """本物のアカウントに同じ内容があれば、その説明。なければ None"""
    if platform == "instagram":
        fl = first_line(text)
        lim = now() - timedelta(days=IG_DAYS)
        for line, ts, mid, *_ in ig_recent() or []:
            try:
                t = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")
            except Exception:
                t = now()
            if fl and line == fl and t >= lim:
                return f"Instagram に同じ1行目の投稿があります（{mid}・{ts}）：{fl}"
    elif platform == "youtube":
        title = (text or "").strip()
        for t, ts, vid, st in yt_recent() or []:
            if title and t == title:
                return f"YouTube に同じタイトルの動画があります（{vid}・{st}・{ts}）：{title}"
    return None


# ---------- 関所 ----------
def claim(platform, keys, text, kind=""):
    """出してよければ「投稿中」を記録して札（dict）を返す。止めるときは None"""
    keys = [k for k in (keys or []) if k] or [line_key(text)]
    dl = os.environ.get("POST_DEADLINE", "").strip()
    if dl:
        try:
            if now() > datetime.fromisoformat(dl):
                warn(f"{platform} {keys}：決まった時刻（{dl}）を過ぎたので、この回は出しません")
                return None
        except ValueError:
            warn(f"POST_DEADLINE を読めませんでした: {dl}")
    for _ in range(6):
        rec, sha = load()
        c = _conflict(rec, platform, keys)
        if c:
            warn(f"{platform} {keys}：同じ内容がもう{'投稿中' if c.get('state') == 'posting' else '出ています'}（{c.get('id') or '-'}・{c.get('at')}）。出しません")
            return None
        d = live_dup(platform, text)
        if d:
            warn(f"{platform} {keys}：{d}。出しません")
            # 記録がずれていたので、本物にあった分を記録に足しておく
            rec["posts"].append({"platform": platform, "keys": keys, "state": "done", "at": now().isoformat(timespec="minutes"), "kind": kind, "line": first_line(text)[:80], "note": "本物のアカウントで見つけた"})
            save(rec, sha, f"SNS投稿の関所：{platform} {keys[0]} は本物のアカウントにあった")
            return None
        tok = {"platform": platform, "keys": keys, "state": "posting", "at": now().isoformat(timespec="minutes"), "kind": kind,
               "line": first_line(text)[:80], "run": os.environ.get("GITHUB_RUN_ID", "")}
        rec.setdefault("posts", []).append(tok)
        if save(rec, sha, f"SNS投稿の関所：投稿中 {platform} {keys[0]}"):
            return tok
        time.sleep(3)
    warn(f"{platform} {keys}：投稿中の記録を書けませんでした（ほかの実行とぶつかり続けた）。安全のため出しません")
    return None


def _update(tok, fn, msg):
    for _ in range(6):
        rec, sha = load()
        hit = None
        for p in rec.get("posts", []):
            if p.get("platform") == tok["platform"] and p.get("keys") == tok["keys"] and p.get("at") == tok["at"] and p.get("state") == "posting":
                hit = p
                break
        if hit is None:
            hit = dict(tok)
            rec.setdefault("posts", []).append(hit)
        if fn(rec, hit) is False:
            return
        if save(rec, sha, msg):
            return
        time.sleep(3)
    warn(f"記録を更新できませんでした: {tok['platform']} {tok['keys']}")


def done(tok, post_id, **extra):
    """投稿が済んだ（post_id が空でも、出したなら済みにする）"""
    if not tok:
        return

    def f(rec, p):
        p["state"] = "done"
        p["id"] = post_id or ""
        p["done_at"] = now().isoformat(timespec="minutes")
        p.update({k: v for k, v in extra.items() if v})
    _update(tok, f, f"SNS投稿の関所：済み {tok['platform']} {tok['keys'][0]}")


def release(tok):
    """投稿に失敗した：投稿中の記録を消す（次の回でもう一度出せるように）"""
    if not tok:
        return

    def f(rec, p):
        rec["posts"] = [x for x in rec["posts"] if x is not p]
    _update(tok, f, f"SNS投稿の関所：失敗 {tok['platform']} {tok['keys'][0]}")


def run(platform, keys, text, fn, kind=""):
    """関所を通して fn() を呼ぶ。止まったら None。fn が例外なら記録を戻して例外をそのまま上げる"""
    tok = claim(platform, keys, text, kind)
    if not tok:
        return None
    try:
        r = fn()
    except BaseException:
        release(tok)
        raise
    if r is None:  # キーが無いなどで出さなかった
        release(tok)
        return None
    done(tok, r if isinstance(r, str) else str(r))
    return r


def check(platform, keys):
    """記録だけで出せるか（作る前の確認用）"""
    return _conflict(load()[0], platform, keys) is None


# ---------- 今までの記録の取りこみ ----------
def import_legacy():
    rec = {"posts": []}
    seen = set()

    def add(platform, keys, pid, at, kind, line=""):
        if not pid:
            return
        k = (platform, str(pid))
        if k in seen:
            return
        seen.add(k)
        rec["posts"].append({"platform": platform, "keys": keys, "id": str(pid), "at": at or "", "state": "done", "kind": kind, "line": line, "note": "取りこみ"})

    try:
        for p in json.load(open("data/sns/reels-log.json", encoding="utf-8"))["posts"]:
            keys = legacy_reel_keys(p.get("slot"), p.get("key"), p.get("at"))
            for pl in ("instagram", "youtube"):
                add(pl, keys, p.get(pl), p.get("at"), f"reel-{p.get('slot')}")
    except FileNotFoundError:
        pass
    try:
        for p in json.load(open("data/sns/ig-images.json", encoding="utf-8"))["posts"]:
            k = p.get("key", "")
            m = re.match(r"hot-(\d{4}-\d{2}-\d{2})$", k)
            add("instagram", [k], p.get("id"), p.get("at"), "carousel")
    except FileNotFoundError:
        pass
    try:
        for slug, v in json.load(open("data/sns/video-posts.json", encoding="utf-8")).get("posts", {}).items():
            for pl in ("instagram", "youtube"):
                x = v.get(pl) or {}
                add(pl, [f"guide-{slug}"], x.get("id"), x.get("at"), "guide-video")
    except FileNotFoundError:
        pass
    for path, kind in (("data/sns/long-posts.json", "long"), ("data/sns/long-posts-retired.json", "long-retired")):
        try:
            for slug, v in json.load(open(path, encoding="utf-8")).items():
                if isinstance(v, dict):
                    add("youtube", [slug], v.get("youtube"), v.get("at"), kind)
        except FileNotFoundError:
            pass
    try:
        for slug, v in json.load(open("data/sns/ig-yt-promo.json", encoding="utf-8")).items():
            for pl in ("instagram", "youtube"):
                add(pl, [f"promo-{slug}-1"], v.get(pl), v.get("at"), "promo")
                p2 = v.get("part2") or {}
                add(pl, [f"promo-{slug}-2"], p2.get(pl), p2.get("at"), "promo")
    except FileNotFoundError:
        pass
    return rec


def merge_legacy():
    """posted.json に、まだ入っていない今までの記録を足す（何度実行してもよい）"""
    cur, sha = load()
    have = {(p.get("platform"), p.get("id")) for p in cur.get("posts", []) if p.get("id")}
    add = [p for p in import_legacy()["posts"] if (p["platform"], p["id"]) not in have]
    cur.setdefault("posts", [])
    cur["posts"] = add + cur["posts"] if not have else cur["posts"] + add
    save(cur, sha, f"SNS投稿の関所：今までの記録を取りこみ（{len(add)}件）")
    return len(add)


# ---------- 毎日の見張り ----------
def audit():
    """本物のアカウントの最近50件で、同じ内容（1行目・タイトル）が2つ以上あるもの"""
    out = {"checked_at": now().isoformat(timespec="minutes"), "instagram": [], "youtube": []}
    ig = ig_recent(50)
    if ig is None:
        out["instagram_error"] = "読めませんでした"
    else:
        g = {}
        for line, ts, mid, cap, mt, link in ig:
            g.setdefault(line, []).append({"id": mid, "at": ts, "type": mt, "url": link})
        out["instagram"] = [{"line": k, "posts": v} for k, v in g.items() if k and len(v) > 1]
        out["instagram_n"] = len(ig)
    yt = yt_recent()
    if yt is None:
        out["youtube_error"] = "読めませんでした"
    else:
        yt = yt[:50]  # 上げた日時が新しい50件（予約中・非公開も含む）
        g = {}
        for t, ts, vid, st in yt:
            g.setdefault(t, []).append({"id": vid, "at": ts, "status": st})
        out["youtube"] = [{"title": k, "videos": v} for k, v in g.items() if len(v) > 1]
        out["youtube_n"] = len(yt)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "import":
        print(f"取りこみ {merge_legacy()} 件")
    elif cmd == "audit":
        r = audit()
        txt = json.dumps(r, ensure_ascii=False, indent=1)
        print(txt)
        if len(sys.argv) > 2:
            open(sys.argv[2], "w", encoding="utf-8").write(txt + "\n")
        n = len(r["instagram"]) + len(r["youtube"])
        if n:
            print(f"::warning::[見張り] 同じ内容の投稿が {n} 組あります")
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
                f.write("## 重複の見張り\n```\n" + txt + "\n```\n")
    elif cmd == "check":
        sys.exit(0 if check(sys.argv[2], sys.argv[3].split(",")) else 1)
    else:
        print(__doc__ or "usage: import | audit | check")
