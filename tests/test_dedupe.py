# 投稿の関所（scripts/sns/dedupe.py）のテスト（2026-12-11 オーナー「ダブりは確実にないように」）
#   python -m pytest tests/test_dedupe.py
# ① 同じ内容キーを2回出そうとすると2回目が止まる
# ② 今の記録のまま30日分の投稿予定を作り（dry-run）、どのプラットフォームでも内容キーと日付が重ならない
# ③ 豆知識・ガイドなどを出し切った状態では、何も出さない（同じものを出し直さない）
import json, os, shutil, sys
from datetime import date, datetime, timedelta, timezone

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "sns"))
os.chdir(ROOT)
os.environ["DEDUPE_LOCAL"] = "1"
os.environ["DEDUPE_LIVE"] = "0"
os.environ.pop("POST_DEADLINE", None)

import dedupe  # noqa: E402
import ig_images  # noqa: E402
import reels  # noqa: E402
import yt_long  # noqa: E402

JST = dedupe.JST


@pytest.fixture()
def store(tmp_path, monkeypatch):
    """今の posted.json の写しで動かす（本物の記録は書きかえない）"""
    p = tmp_path / "posted.json"
    if os.path.exists("data/sns/posted.json"):
        shutil.copy("data/sns/posted.json", p)
    else:
        p.write_text(json.dumps(dedupe.import_legacy(), ensure_ascii=False))
    monkeypatch.setattr(dedupe, "PATH", str(p))
    return p


# ① ---------------------------------------------------------------
def test_same_key_twice_is_blocked(store):
    calls = []
    r1 = dedupe.run("instagram", ["test-key-1"], "テスト1行目\n本文", lambda: calls.append(1) or "id-1")
    r2 = dedupe.run("instagram", ["test-key-1"], "別の1行目", lambda: calls.append(2) or "id-2")
    assert r1 == "id-1" and r2 is None and calls == [1]
    # ほかのプラットフォームなら別に数える
    assert dedupe.run("youtube", ["test-key-1"], "タイトル", lambda: "yt-1") == "yt-1"
    # 「投稿中」の間も止まる
    tok = dedupe.claim("instagram", ["test-key-2"], "a")
    assert tok and dedupe.claim("instagram", ["test-key-2"], "b") is None
    # 失敗したら戻して、次の回で出せる
    dedupe.release(tok)
    assert dedupe.claim("instagram", ["test-key-2"], "c") is not None


def test_keys_shared_between_reel_and_carousel(store):
    """豆知識の同じ題材は、リールとカルーセルで同じキー（どちらかが出ていれば、もう一方は出ない）"""
    assert dedupe.legacy_reel_keys("trivia", "trivia-oshio") == ["trivia-oshio"]
    assert "trivia-oshio" in dedupe.used("instagram")
    t = reels.pick_trivia()
    assert t is None or f"trivia-{t['id']}" not in dedupe.used("instagram")


def test_jikan_keys_are_dates(store):
    assert dedupe.legacy_reel_keys("spots", "spots-2026-12-10") == ["jikan-2026-12-10"]
    assert dedupe.legacy_reel_keys("tomorrow", "tomorrow-2026-12-10") == ["jikan-2026-12-10"]
    assert dedupe.legacy_reel_keys("weekend", "weekend-2026-11-27") == ["jikan-2026-11-28", "jikan-2026-11-29"]
    # 12/10 の分は前の日に「明日」で出ているので、もう出ない
    assert not dedupe.check("instagram", ["jikan-2026-12-10"])


def test_deadline(store, monkeypatch):
    monkeypatch.setenv("DEDUPE_NOW", "2026-12-12T00:30+09:00")
    monkeypatch.setenv("POST_DEADLINE", "2026-12-12T00:00:00+09:00")
    assert dedupe.claim("instagram", ["jikan-2099-01-01"], "x") is None


def test_live_title_check(store, monkeypatch):
    """記録がずれていても、本物のアカウントに同じタイトル・1行目があれば止まる"""
    monkeypatch.setitem(dedupe._live, "youtube", [("大潮・小潮ってなに？【ツレドキ関西】 #Shorts", "2026-12-10T05:00:00Z", "gX7Wd_cZWRg", "public")])
    monkeypatch.setitem(dedupe._live, "instagram", [("【釣りの豆知識】大潮・小潮ってなに？", "2026-12-10T05:00:00+0000", "1", "", "VIDEO", "")])
    assert dedupe.claim("youtube", ["brand-new-key"], "大潮・小潮ってなに？【ツレドキ関西】 #Shorts") is None
    assert dedupe.claim("instagram", ["brand-new-key-2"], "【釣りの豆知識】大潮・小潮ってなに？\n本文") is None


# ② ---------------------------------------------------------------
def plan_30_days(start=None, days=30):
    """今の記録から30日分の投稿予定を作る（実際に投稿する処理と同じ選び方）。[(日付, プラットフォーム, 種類, 内容キー)]
    start を省くと今日（日本時間）から。日付を固定すると、日がたつにつれて済んだ「釣れる時間」が予定から抜けて落ちる（2026-12-21）"""
    if start is None:
        start = (datetime.now(timezone.utc) + timedelta(hours=9)).date().isoformat()
    used = {"instagram": set(dedupe.used("instagram")), "youtube": set(dedupe.used("youtube"))}
    plan = []

    def take(d, pl, kind, keys):
        keys = [keys] if isinstance(keys, str) else keys
        if set(keys) & used[pl]:
            return False  # 関所で止まる（出さない）
        used[pl].update(keys)
        plan.append((d, pl, kind, tuple(keys)))
        return True

    for i in range(days):
        d0 = date.fromisoformat(start) + timedelta(days=i)
        d = d0.isoformat()
        # 長尺（水・土）・カワドキ
        for slug in (yt_long.slots().get(d, ""), yt_long.kawa().get("slots", {}).get(d, "")):
            if slug:
                take(d, "youtube", "long", [slug])
        # ショート・Instagram の3Dリール
        if d >= yt_long.NEW_FROM:
            for sh, full, t, yt in yt_long._short_plan(d):
                if yt:
                    take(d, "youtube", "short", [sh])
                take(d, "instagram", "reel", [sh])
        # カルーセル（day・eve・night）。2027-01-05 からは data/sns/ig-plan.json の順
        igp = ig_images.load_plan()
        planned = bool(igp) and d >= igp["start"]
        for slot in ("day", "eve", "night"):
            if slot == "eve":
                name = igp.get("eve", {}).get(d) if planned else None
                if name == "trivia":
                    t = reels.pick_trivia(used["instagram"], kind="carousel")
                    name = f"trivia-{t['id']}" if t else None
                elif name and not os.path.exists(f"content/zokuhen/{name}.json"):
                    name = f"ig-manual-{name}"
                if name:
                    take(d, "instagram", "carousel-eve", [name, f"slot-eve-{d}"])
                continue
            if slot == "night" and planned and ig_images.night_rests(used["instagram"], d):
                continue
            k = d0.toordinal() % 2
            order = [ig_images.FEATURES and (lambda u: next(([f["key"]] for f in ig_images.FEATURES if f["key"] not in u), None)),
                     (lambda u: (lambda g: [f"guide-{g['slug']}"] if g else None)(ig_images.pick_guide(u))),
                     (lambda u: (lambda t: [f"trivia-{t['id']}"] if t else None)(reels.pick_trivia(u, kind="carousel"))),
                     (lambda u: (lambda c: ig_images.column_keys(c) if c else None)(ig_images.pick_column(u, igp if planned else None)))]
            if (k == 0) != (slot == "night"):
                order[1], order[2] = order[2], order[1]
            if planned:
                order = [order[0], order[3]] + order[1:3] if slot == "day" else order
            for fn in order:
                keys = fn(used["instagram"])
                if keys:
                    take(d, "instagram", f"carousel-{slot}", keys)
                    break
        # 豆知識のリール（00:00、Instagram だけ）
        t = reels.pick_trivia(used["instagram"])
        if t:
            take(d, "instagram", "reel-trivia", [f"trivia-{t['id']}"])
        # 明日の釣れる時間（18:00〜23:59。金曜は週末版）
        for hm in ("18:07", "21:07"):  # 2回目は出せなかったときの補い（関所で二重にならない）
            tt = datetime.fromisoformat(f"{d}T{hm}:00+09:00")
            ds = [x for x in ig_images.jikan_targets(tt) if f"jikan-{x}" not in used["instagram"]]
            if ds:
                take(d, "instagram", "carousel-jikan", dedupe.jikan_keys(ds))
    return plan


def test_30_day_plan_has_no_duplicates(store):
    plan = plan_30_days()
    seen = {}
    for d, pl, kind, keys in plan:
        for k in keys:
            assert (pl, k) not in seen, f"{pl} {k} が {seen.get((pl, k))} と {d} の2回"
            seen[(pl, k)] = d
    # 釣れる時間は1つの日付につき1回
    jd = [k for d, pl, kind, keys in plan if kind == "carousel-jikan" for k in keys]
    assert len(jd) == len(set(jd))
    assert len(set(jd)) >= 25  # 30日分の夜で、ほぼ毎日の分が出る（金曜は土・日をまとめる）
    # 今までに出したものとも重ならない
    for d, pl, kind, keys in plan:
        assert not set(keys) & dedupe.used(pl), f"{d} {pl} {keys} はもう出ている"
    # YouTube に出すのは長尺とそのショートだけ（豆知識・ガイドは出さない）
    assert all(kind in ("long", "short") for d, pl, kind, keys in plan if pl == "youtube")
    # 打ち切りの #4・#5 は出さない
    flat = {k for _, _, _, keys in plan for k in keys}
    assert not any("nayami-negakari" in k or "nayami-sabiki" in k for k in flat)


def test_saturday_after_weekend_post_is_skipped(store):
    """金曜に週末版（土・日）を出したら、土曜の夜は日曜の分を重ねて出さない"""
    tok = dedupe.claim("instagram", dedupe.jikan_keys(["2027-01-02", "2027-01-03"]), "【週末の釣れる時間】")
    dedupe.done(tok, "x")
    sat = datetime.fromisoformat("2027-01-02T19:00:00+09:00")
    u = dedupe.used("instagram")
    assert [x for x in ig_images.jikan_targets(sat) if f"jikan-{x}" not in u] == []
    # 朝（18時より前）は出さない
    assert ig_images.jikan_targets(datetime.fromisoformat("2027-01-04T06:00:00+09:00")) == []


def _make_at(monkeypatch, tmp_path, slot, at, used):
    monkeypatch.setattr(ig_images, "now", lambda: datetime.fromisoformat(at))
    monkeypatch.setattr(ig_images.dedupe, "used", lambda platform, rec=None: set(used))
    out = tmp_path / f"{slot}-{at[:13]}"
    ig_images.make(slot, str(out))
    return json.load(open(out / "post.json", encoding="utf-8")) if (out / "post.json").exists() else None


def test_ig_plan_slots(tmp_path, monkeypatch):
    """2027-01-05 から：昼はコラム、夜はしぼった豆知識、20:30 は ig-plan.json にある日だけ"""
    base = {f["key"] for f in ig_images.FEATURES} | {f"guide-{json.load(open(f, encoding='utf-8'))['slug']}" for f in __import__("glob").glob("content/guides/[!_]*.json")}
    # 1/4 までは今までどおり（豆知識が先）
    assert _make_at(monkeypatch, tmp_path, "day", "2027-01-04T12:15:00+09:00", base)["key"].startswith("trivia-")
    p = _make_at(monkeypatch, tmp_path, "day", "2027-01-05T12:15:00+09:00", base)
    assert p["keys"] == ["column-manchou-kanchou-teibou", "slot-day-2027-01-05"]
    assert _make_at(monkeypatch, tmp_path, "night", "2027-01-05T22:40:00+09:00", base)["key"].startswith("trivia-")
    # 20:30：予定のない日は出さない。続編は出る。22:30 を過ぎたら出さない
    assert _make_at(monkeypatch, tmp_path, "eve", "2027-01-06T20:15:00+09:00", base) is None
    p = _make_at(monkeypatch, tmp_path, "eve", "2027-01-09T20:15:00+09:00", base)
    assert p["keys"] == ["zoku-mebaring-tsurenai", "slot-eve-2027-01-09"]
    assert p["deadline"].startswith("2027-01-09T22:30")
    # 火・金に3Dが出た日だけ night を休む。3Dが出ていなければ night は出る
    assert _make_at(monkeypatch, tmp_path, "night", "2027-01-08T22:40:00+09:00", base | {"slot-eve-2027-01-08"}) is None
    assert _make_at(monkeypatch, tmp_path, "night", "2027-01-08T22:41:00+09:00", base)
    assert _make_at(monkeypatch, tmp_path, "night", "2027-01-09T22:40:00+09:00", base | {"slot-eve-2027-01-09"})


def test_ig_plan_names_exist():
    """ig-plan.json に書いた名前の中身が本当にある（書きまちがいで枠が空かないように）"""
    plan = ig_images.load_plan()
    slugs = {json.load(open(f, encoding="utf-8"))["slug"] for f in __import__("glob").glob("content/columns/[!_]*.json")}
    assert set(plan["column_order"]) | set(plan["column_skip"]) <= slugs
    assert not set(plan["column_order"]) & set(plan["column_skip"])
    for d, name in plan["eve"].items():
        date.fromisoformat(d)
        assert name == "trivia" or os.path.exists(f"content/zokuhen/{name}.json") or os.path.exists(f"content/sns/ig/{name}/caption.txt"), f"{d} {name}"


def test_reel_only_trivia():
    """"use": "reel" の豆知識は、カルーセルには出さず、リールが先に使う"""
    items = json.load(open("content/trivia.json", encoding="utf-8"))
    only = {x["id"] for x in items if x.get("use") == "reel"}
    assert reels.pick_trivia(set())["id"] in only
    assert reels.pick_trivia(set(), kind="carousel")["id"] not in only
    rest = {f"trivia-{x['id']}" for x in items if x["id"] not in only}
    assert reels.pick_trivia(rest, kind="carousel") is None


# ③ ---------------------------------------------------------------
def test_exhausted_topics_post_nothing(store, tmp_path, monkeypatch):
    import glob
    every = set()
    every |= {f"trivia-{x['id']}" for x in json.load(open("content/trivia.json", encoding="utf-8"))}
    every |= {f"guide-{json.load(open(f, encoding='utf-8'))['slug']}" for f in glob.glob("content/guides/*.json") if not os.path.basename(f).startswith("_")}
    every |= {f["key"] for f in ig_images.FEATURES}
    every |= {f"column-{json.load(open(f, encoding='utf-8'))['slug']}" for f in glob.glob("content/columns/*.json") if not os.path.basename(f).startswith("_")}
    rec = json.loads(store.read_text())
    rec["posts"].append({"platform": "instagram", "keys": sorted(every), "state": "done", "at": "2026-12-11T00:00+09:00"})
    store.write_text(json.dumps(rec, ensure_ascii=False))
    assert reels.pick_trivia() is None
    assert ig_images.pick_guide(dedupe.used("instagram")) is None
    assert ig_images.pick_column(dedupe.used("instagram")) is None
    # リールの make は何も作らない
    out = tmp_path / "reel"
    reels.make("trivia", str(out))
    assert not (out / "post.json").exists()
    # カルーセルの make も何も作らない（出し直さない）
    for slot in ("night", "day", "eve"):
        o = tmp_path / slot
        ig_images.make(slot, str(o))
        assert not (o / "post.json").exists()


def test_no_recycling_lines_left():
    """「出し切ったら最初から出し直す」行が残っていない"""
    import re
    for f in glob_py():
        src = open(f, encoding="utf-8").read()
        assert not re.search(r"\[len\(done\) % len\(", src), f


def glob_py():
    import glob
    return glob.glob("scripts/sns/*.py")


def test_every_sender_goes_through_the_gate():
    """Instagram・YouTube・Threads・X に投稿する API（media_publish・videos のアップロードなど）を呼ぶ関数は、関所（dedupe.run）から呼ばれる"""
    import re
    senders = {
        "scripts/sns/reels.py": ["_ig_reel", "_yt_short"],
        "scripts/sns/video_post.py": ["_post_instagram", "_post_youtube"],
        "scripts/sns/ig_images.py": ["_publish"],
        "scripts/sns/ig_carousel.py": ["_post"],
        "scripts/sns/ig_single.py": ["_post"],
        "scripts/sns/post.py": ["_post_threads", "_post_x"],
        "scripts/sns/yt_long.py": ["upload"],
    }
    pat = re.compile(r"media_publish|threads_publish\b|api\.x\.com/2/tweets|upload/youtube/v3/videos\?")
    for f in glob_py():
        src = open(f, encoding="utf-8").read()
        if not pat.search(src):
            continue
        assert f in senders, f"{f} が投稿の API を呼んでいるのに、関所の一覧にない"
        assert "dedupe.run(" in src, f"{f} が関所を通していない"
        # API を呼ぶ行は、一覧の関数の中にある
        funcs = [(m.start(), m.group(1)) for m in re.finditer(r"^\s*def (\w+)\(", src, re.M)]
        for m in pat.finditer(src):
            owner = [n for pos, n in funcs if pos < m.start()][-1]
            assert owner in senders[f], f"{f} の {owner} が関所を通さずに投稿の API を呼んでいる"


def _ig_publishers():
    """Instagram に投稿する処理を持つスクリプト（media_publish・ig_reel(・post_instagram などを呼ぶもの）"""
    import glob, re
    pat = re.compile(r'media_publish|ig_reel\(|dedupe\.run\("instagram"|_publish\(|post_instagram')
    return {os.path.basename(f)[:-3] for f in glob.glob("scripts/sns/*.py")
            if pat.search(open(f, encoding="utf-8").read())}


def test_every_ig_workflow_is_in_ig_post():
    """Instagram の API で投稿する job は、全部 concurrency group「ig-post」（同時に2つ投稿しない。2026-12-12）"""
    import glob, re
    import yaml
    pubs = _ig_publishers() - {"dedupe"}  # 関所そのもの（読むだけの確認）は除く
    pat = re.compile(r"scripts/sns/(" + "|".join(sorted(pubs)) + r")\.py\b[^\n]*")
    read_only = re.compile(r"\b(id|compose|make|dry|plan|check|list|due)\b")

    def group(c):
        if isinstance(c, str):
            return c
        return (c or {}).get("group")

    checked = 0
    for wf in sorted(glob.glob(".github/workflows/*.yml")):
        y = yaml.safe_load(open(wf, encoding="utf-8"))
        wg = group(y.get("concurrency"))
        for name, job in (y.get("jobs") or {}).items():
            text = yaml.safe_dump(job, allow_unicode=True)
            if "secrets.IG_TOKEN" not in text:
                continue  # Instagram の鍵を渡していない job は投稿できない
            posts = [m.group(0) for m in pat.finditer(text)]
            posts = [p for p in posts if not read_only.match(p.split(".py", 1)[1].strip() or "x")]
            if not posts:
                continue
            checked += 1
            jg = group(job.get("concurrency"))
            assert "ig-post" in (jg, wg), f"{wf} の job「{name}」が Instagram に投稿するのに concurrency group が ig-post でない（job={jg}, workflow={wg}）: {posts[0]}"
    assert checked >= 8, f"確かめた job が少なすぎる（{checked}）"


def test_carousel_slot_only_once(tmp_path, monkeypatch):
    """day・night のカルーセルは同じ枠で1回だけ（2026-12-14：遅れた cron と手動・予定タスクの起動が重なっても2件目を出さない）"""
    import importlib, sys
    sys.path.insert(0, "scripts/sns")
    import ig_images
    importlib.reload(ig_images)
    monkeypatch.setenv("DEDUPE_NOW", "2026-12-14T12:40:00+09:00")
    monkeypatch.setattr(ig_images, "now", lambda: __import__("datetime").datetime.fromisoformat("2026-12-14T12:40:00+09:00"))
    monkeypatch.setattr(ig_images.dedupe, "used", lambda platform, rec=None: {"slot-day-2026-12-14"})
    out = tmp_path / "ig"
    ig_images.make("day", str(out))
    assert not (out / "post.json").exists()


def test_carousel_not_too_early(tmp_path, monkeypatch):
    """遅れた定時実行が昼に届いても、night（23:00）を昼に出さない（2026-12-14）"""
    import datetime as _dt
    monkeypatch.setattr(ig_images, "now", lambda: _dt.datetime.fromisoformat("2026-12-14T13:33:00+09:00"))
    monkeypatch.setattr(ig_images.dedupe, "used", lambda platform, rec=None: set())
    out = tmp_path / "ig"
    ig_images.make("night", str(out))
    assert not (out / "post.json").exists()


# ④ 2026-12-17：short-cg-fune-ito に tags がなく、21:17 のショートの投稿が KeyError で止まった。
#    ショートの台本は全部、投稿に要る項目を持ち、キャプションが作れること
def test_every_short_can_build_caption():
    import cg_short
    bad = []
    for f in sorted(os.listdir("content/cg")):
        if not (f.startswith("short-") and f.endswith(".json")):
            continue
        src = json.load(open(os.path.join("content/cg", f), encoding="utf-8"))
        miss = [k for k in ("title", "caption", "tags") if not src.get(k)]
        if miss:
            bad.append(f"{f}: {miss}")
            continue
        cg_short.caption(src)
    assert not bad, bad
