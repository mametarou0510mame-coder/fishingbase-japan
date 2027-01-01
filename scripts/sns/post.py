"""
ツレドキ関西の自動投稿（Threads・X）。.github/workflows/sns.yml から動かす。

  python post.py compose <mode> <outdir>  … 投稿文を作る（mode: auto / tomorrow / weekend / catches）
  python post.py compose neta:<id> <outdir>  … content/threads/neta.json のネタ1本（Threads だけ。オーナーの go が出たものだけ）
  python post.py compose neta <outdir>       … 朝のネタ枠：neta.json の "go" の日が来たもののうち、まだ出していない先頭の1本（7〜11時台だけ・1日1本）
  python post.py publish <outdir>         … キーが設定されているSNSに投稿する（未設定なら何もしない）
  python post.py check                    … Threads の鍵が使えるかだけ確かめる（投稿しない）

- auto は日本時間で決める：12〜17時台＝釣果まとめ（catches）、18〜23時台＝明日のねらい目（tomorrow。金曜は weekend）、それ以外は出さない。
- 内容はサイトの /sns/today.json から作る。釣果は施設・釣具店の発表の事実だけ。データが古いときは出さない。
- 投稿は関所（dedupe.py）を通す。同じ日付のねらい目・同じ日の釣果は、SNSごとに1回だけ。
- Xは従量課金で、リンク付きは高いため、リンクなし・1日2件（リンクはプロフィールに置く）。
"""
import base64, hashlib, hmac, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, uuid
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dedupe  # noqa: E402  投稿の関所

SITE = "https://tsuredoki-kansai.mametarou0510mame.workers.dev"
WEEK = "月火水木金土日"
TOPIC = "釣り"  # Threads のトピック（1投稿に1つ）


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TsuredokiKansai-SNS/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def md(date):
    d = datetime.strptime(date, "%Y-%m-%d")
    return f"{d.month}/{d.day}({WEEK[d.weekday()]})"


def best(spot, date):
    ws = spot["days"].get(date, {}).get("windows", [])
    return max([w["score"] for w in ws], default=0)


def ranking(data, date, n=3):
    spots = [s for s in data["spots"] if best(s, date) > 0]
    spots.sort(key=lambda s: (-best(s, date), -s.get("recentReports", 0)))
    return spots[:n]


def win_text(w):
    r = "・".join(w["reasons"])
    return f"{w['grade']}{w['from']}〜{w['to']}時" + (f"（{r}）" if r else "")


def windy_count(data, date):
    return sum(1 for s in data["spots"] if (s["days"].get(date, {}).get("maxWind") or 0) >= 10)


def plus(date, n):
    return (datetime.strptime(date, "%Y-%m-%d") + timedelta(days=n)).strftime("%Y-%m-%d")


def has_date(data, date):
    return any(d["date"] == date for d in data["dates"])


def tide_name(data, date):
    return next((d["tideName"] for d in data["dates"] if d["date"] == date), "")


# ---- 投稿文 ----


def x_weight(text):
    """Xの文字数の数え方（日本語などは2、英数字は1、URLは23）"""
    text = re.sub(r"https?://\S+", "x" * 23, text)
    return sum(1 if ord(c) < 0x1100 else 2 for c in text)


def fit_x(lines, tail, limit=270):
    """上限を超えるときは、見出し以外の行を後ろから省く"""
    lines = list(lines)
    while x_weight("\n".join(lines + [tail])) > limit and len(lines) > 1:
        lines.pop()
    return "\n".join(lines + [tail])


def short(text):
    """X用に、釣り場名の「（ヤザワ渡船）」のような渡船名の括弧だけを省く"""
    return re.sub(r"（[^）]*渡船）", "", text)


def compose_tomorrow(data, today):
    day = plus(today, 1)
    if not has_date(data, day):
        return None
    top = ranking(data, day)
    windy = windy_count(data, day)
    lines = [f"【明日のねらい目】{md(day)} {tide_name(data, day)}"]
    for i, s in enumerate(top, 1):
        w = max(s["days"][day]["windows"], key=lambda x: x["score"])
        lines.append(f"{'①②③'[i-1]}{s['name']} {win_text(w)}")
    if not top:
        lines.append("明日は営業時間内に目立つねらい目が少ない日です。")
    if windy:
        lines.append(f"⚠ {windy}か所で風速10m以上の予報。無理な釣行は控えましょう")
    x = fit_x([short(l) if l[:1] in "①②③" else l for l in lines], "#関西釣り")
    threads = "\n".join(lines) + f"\n\n潮の動き・朝夕のまずめ・営業時間・風の予報から計算した目安です。\n{SITE}/"
    return {"x": x, "threads": threads, "keys": dedupe.jikan_keys([day])}


def highlights(items, n=4):
    best_by_spot = {}
    for it in items:
        if "種類不明" in it["species"] or not (it["sizeCm"] or it["count"]):  # 大きさも数も無いものは、見出しだけになるので載せない
            continue
        key = it["spot"]
        score = (it["sizeCm"] or 0) * 10 + min(it["count"] or 0, 500)
        if key not in best_by_spot or score > best_by_spot[key][0]:
            best_by_spot[key] = (score, it)
    picks = sorted(best_by_spot.values(), key=lambda x: -x[0])[:n]
    out = []
    for _, it in picks:
        cnt = it["count"] or 0
        if cnt >= 20:
            val = f"{cnt:,}匹" + (f"（〜{it['sizeCm']:g}cm）" if it["sizeCm"] else "")
        else:
            val = f"{it['sizeCm']:g}cm" if it["sizeCm"] else (f"{cnt}匹" if cnt else "")
        out.append((it["name"].split("（")[0], f"{it['species'].split('（')[0]} {val}".strip(), it["source"]))
    return out


def compose_catches(data, today):
    # いちばん新しい日の釣果。2日より前のものは「最新」にならないので出さない
    day = max(data["catches"], default=None)
    if not day or day < plus(today, -2):
        return None
    hs = highlights(data["catches"][day])
    if not hs:
        return None
    head = f"【{'今日' if day == today else md(day)}の釣果ハイライト】"
    lines = [head] + [f"・{n}：{c}" for n, c, _ in hs]
    x = fit_x([short(l) for l in lines], "（各施設・釣具店の発表より）\n#関西釣り #釣果情報")
    threads = "\n".join(lines) + "\n\n各施設・渡船・釣具店が公開した釣果をまとめています。詳しくは各釣り場のページへ。\n" + f"{SITE}/kansai/area/"
    return {"x": x, "threads": threads, "keys": [f"catches-{day}"]}


def compose_weekend(data, today):
    t = datetime.strptime(today, "%Y-%m-%d")
    sat = plus(today, (5 - t.weekday()) % 7)
    sun = plus(sat, 1)
    lines = ["【週末の釣り予報】"]
    for d in (sat, sun):
        if not any(s["days"].get(d) for s in data["spots"]):
            continue
        top = ranking(data, d, 2)
        lines.append(f"{md(d)} {tide_name(data, d)}")
        for s in top:
            w = max(s["days"][d]["windows"], key=lambda x: x["score"])
            lines.append(f"・{s['name']} {win_text(w)}")
        wc = windy_count(data, d)
        if wc:
            lines.append(f"  ⚠ 風10m以上の予報 {wc}か所")
    if len(lines) == 1:
        return None
    x = fit_x([short(l) for l in lines], "#関西釣り")
    threads = "\n".join(lines) + f"\n\n天気は直前に変わることがあります。出かける前に最新の予報を確認してください。\n{SITE}/"
    return {"x": x, "threads": threads, "keys": dedupe.jikan_keys([sat, sun])}


# ---- 投稿 ----
def http(method, url, data=None, headers=None):
    body = urllib.parse.urlencode(data).encode() if isinstance(data, dict) else data
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {e.read()[:300]!r}")


def http_final(what, *args):
    """投稿を確定する呼び出し。はっきり断られたとき（4xx）だけ失敗にする。
    返事が来ない・5xx のときは、実は投稿できていることがあるので、二重に出さないよう「出した」とみなす"""
    try:
        return http(*args)
    except RuntimeError as e:
        if not str(e).startswith("HTTP 5"):
            raise
        err = e
    except (OSError, ValueError) as e:
        err = e
    print(f"::warning::[sns] {what}: 投稿できたか確かめられません（{err}）。二重投稿を防ぐため、出し直しません")
    return {}


def _post_threads(text):
    token = os.environ["THREADS_TOKEN"]
    uid = os.environ.get("THREADS_USER_ID") or "me"  # 未設定ならトークンの持ち主（me）に投稿する
    make = lambda **tag: http("POST", f"https://graph.threads.net/v1.0/{uid}/threads", {"media_type": "TEXT", "text": text, "access_token": token, **tag})
    try:
        c = make(topic_tag=TOPIC)
    except RuntimeError as e:  # 下書きの段階なので、トピックなしで作り直しても二重にはならない
        print(f"::warning::[sns] Threads: トピックを付けられないので、なしで出します（{e}）")
        c = make()
    time.sleep(5)
    r = http_final("Threads", "POST", f"https://graph.threads.net/v1.0/{uid}/threads_publish", {"creation_id": c["id"], "access_token": token})
    return r.get("id") or "unknown"


def oauth1_header(method, url, ck, cs, at, ats):
    q = lambda s: urllib.parse.quote(str(s), safe="~")
    p = {
        "oauth_consumer_key": ck,
        "oauth_nonce": uuid.uuid4().hex,
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(int(time.time())),
        "oauth_token": at,
        "oauth_version": "1.0",
    }
    base = "&".join([method, q(url), q("&".join(f"{q(k)}={q(v)}" for k, v in sorted(p.items())))])
    key = f"{q(cs)}&{q(ats)}".encode()
    p["oauth_signature"] = base64.b64encode(hmac.new(key, base.encode(), hashlib.sha1).digest()).decode()
    return "OAuth " + ", ".join(f'{q(k)}="{q(v)}"' for k, v in sorted(p.items()))


def _post_x(text):
    keys = [os.environ[k] for k in X_KEYS]
    url = "https://api.x.com/2/tweets"
    h = {"Authorization": oauth1_header("POST", url, *keys), "Content-Type": "application/json"}
    r = http_final("X", "POST", url, json.dumps({"text": text}).encode(), h)
    return r.get("data", {}).get("id") or "unknown"


X_KEYS = ("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET")
TARGETS = [("threads", ("THREADS_TOKEN",), _post_threads), ("x", X_KEYS, _post_x)]


def pick_mode(t):
    """日本時間の時刻から出すものを決める。遅れて動いた回（0〜11時台）は出さない"""
    if 12 <= t.hour < 18:
        return "catches"
    if t.hour >= 18:
        return "weekend" if t.weekday() == 4 else "tomorrow"
    return None


def compose(data, mode, t):
    if t - datetime.fromisoformat(data["generatedAt"].replace("Z", "+00:00")) > timedelta(hours=24):
        print("::warning::[sns] サイトのデータが24時間より古いので、出しません")
        return None
    fn = {"tomorrow": compose_tomorrow, "weekend": compose_weekend, "catches": compose_catches}[mode]
    return fn(data, t.strftime("%Y-%m-%d"))


def compose_neta(nid):
    text = next(x["text"] for x in json.load(open("content/threads/neta.json", encoding="utf-8")) if x["id"] == nid)
    return {"threads": text, "keys": [f"neta-{nid}"]}


def compose_next_neta(t):
    """朝の枠。オーナーの go が出たネタ（"go" に出してよい日）を、その日以降に並び順で1日1本だけ"""
    if not 7 <= t.hour < 12:
        return None
    day = f"neta-day-{t.strftime('%Y-%m-%d')}"
    used = dedupe.used("threads")
    if day in used:
        return None
    for x in json.load(open("content/threads/neta.json", encoding="utf-8")):
        if x.get("go") and x["go"] <= day[9:] and f"neta-{x['id']}" not in used:
            return {"threads": x["text"], "keys": [f"neta-{x['id']}", day]}
    return None


def publish(post):
    """投稿する。失敗したSNSの名前を返す"""
    failed = []
    for name, need, fn in TARGETS:
        if name not in post:
            continue
        if not all(os.environ.get(k) for k in need):
            print(f"::notice::[sns] {name}: skip（キー未設定）")
            continue
        try:
            r = dedupe.run(name, post["keys"], post[name], lambda: fn(post[name]), kind="text")
            print(f"::notice::[sns] {name}: " + (f"ok {r}" if r else "skip（関所で止めた）"))
        except Exception as e:
            print(f"::error::[sns] {name}: 失敗 {e}")
            failed.append(name)
    return failed


def check_threads():
    """鍵の持ち主と、24時間の投稿枠を読む（枠は投稿の権限がないと読めない）"""
    token = os.environ.get("THREADS_TOKEN")
    if not token:
        sys.exit("::error::[sns] THREADS_TOKEN が未設定です")
    q = urllib.parse.urlencode({"access_token": token})
    me = http("GET", f"https://graph.threads.net/v1.0/me?fields=id,username&{q}")
    lim = http("GET", f"https://graph.threads.net/v1.0/me/threads_publishing_limit?fields=quota_usage,config&{q}")
    print(f"::notice::[sns] Threads の鍵は使えます：@{me.get('username')}　投稿枠 {lim.get('data')}")


def main():
    cmd, out = sys.argv[1], sys.argv[-1]
    if cmd == "check":
        return check_threads()
    path = os.path.join(out, "post.json")
    if cmd == "compose":
        now = dedupe.now()
        mode = pick_mode(now) if sys.argv[2] == "auto" else sys.argv[2]
        if mode == "neta":
            post = compose_next_neta(now)
        elif mode and mode.startswith("neta:"):
            post = compose_neta(mode[5:])
        else:
            post = compose(get_json(f"{SITE}/sns/today.json"), mode, now) if mode else None
        if not post:
            print("::notice::[sns] この回は投稿する内容がありません")
            return
        os.makedirs(out, exist_ok=True)
        json.dump(post, open(path, "w"), ensure_ascii=False, indent=1)
        print("\n\n".join(f"## {k}\n{post[k]}" for k in ("x", "threads") if k in post))
    elif cmd == "publish" and os.path.exists(path):
        if publish(json.load(open(path))):
            sys.exit(1)


if __name__ == "__main__":
    main()
