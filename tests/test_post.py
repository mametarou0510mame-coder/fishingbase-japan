# Threads・X の自動投稿（scripts/sns/post.py）のテスト
#   python -m pytest tests/test_post.py
import json, os, sys, urllib.error
from datetime import datetime

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "sns"))
os.environ["DEDUPE_LOCAL"] = "1"
os.environ["DEDUPE_LIVE"] = "0"

import dedupe  # noqa: E402
import post  # noqa: E402

KEYS = ("THREADS_TOKEN", "THREADS_USER_ID", *post.X_KEYS)


def at(s):
    return datetime.fromisoformat(s + "+09:00")


def site(n=6):
    days = ["2027-01-01", "2027-01-02", "2027-01-03"]
    w = {"score": 5, "grade": "◎", "from": 6, "to": 9, "reasons": ["潮が動く", "朝まずめ"]}
    return {
        "generatedAt": "2026-12-31T22:36:51.430Z",
        "dates": [{"date": d, "tideName": "小潮"} for d in days],
        "spots": [{"name": f"とても長い名前の海づり公園{i}（ヤザワ渡船）", "recentReports": i, "days": {d: {"windows": [w], "maxWind": 12} for d in days}} for i in range(n)],
        "catches": {"2026-12-31": [{"spot": f"s{i}", "name": f"海づり公園{i}", "species": "メバル", "sizeCm": 20 + i, "count": 2, "source": "x"} for i in range(n)]},
    }


@pytest.fixture()
def env(tmp_path, monkeypatch):
    p = tmp_path / "posted.json"
    p.write_text(json.dumps({"posts": []}))
    monkeypatch.setattr(dedupe, "PATH", str(p))
    monkeypatch.delenv("POST_DEADLINE", raising=False)
    for k in KEYS:
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(post.time, "sleep", lambda s: None)
    return monkeypatch


def test_mode_by_time():
    assert post.pick_mode(at("2027-01-01T02:24")) is None  # 遅れて夜中に動いた回は出さない
    assert post.pick_mode(at("2027-01-01T10:53")) is None
    assert post.pick_mode(at("2027-01-01T12:40")) == "catches"
    assert post.pick_mode(at("2027-01-01T18:40")) == "weekend"  # 金曜
    assert post.pick_mode(at("2027-01-03T18:40")) == "tomorrow"


@pytest.mark.parametrize("mode,first,keys", [
    ("tomorrow", "【明日のねらい目】1/2(土) 小潮", ["jikan-2027-01-02"]),
    ("weekend", "【週末の釣り予報】", ["jikan-2027-01-02", "jikan-2027-01-03"]),
    ("catches", "【12/31(木)の釣果ハイライト】", ["catches-2026-12-31"]),
])
def test_text(mode, first, keys):
    p = post.compose(site(), mode, at("2027-01-01T18:40"))
    assert p["keys"] == keys
    assert p["x"].startswith(first) and p["threads"].startswith(first)
    assert "http" not in p["x"] and post.x_weight(p["x"]) <= 280  # X はリンクなし（リンク付きは料金が高い）
    assert len(p["threads"]) <= 500


def test_old_data_is_not_posted():
    assert post.compose(site(), "tomorrow", at("2027-01-02T18:40")) is None  # データが24時間より古い
    d = site()
    d["generatedAt"] = "2027-01-03T03:00:00Z"
    assert post.compose(d, "tomorrow", at("2027-01-03T18:40")) is None  # 明日の日付がない
    assert post.compose(d, "catches", at("2027-01-03T12:40")) is None  # 釣果が3日前


def test_only_platforms_with_keys_and_only_once(env):
    calls = []
    env.setattr(post, "http", lambda m, url, *a: calls.append(url) or {"id": "1"})
    p = post.compose(site(), "tomorrow", at("2027-01-01T18:40"))
    assert post.publish(p) == [] and calls == []  # キーなし：何もしない・記録もしない
    env.setenv("THREADS_TOKEN", "t")
    assert post.publish(p) == [] and len(calls) == 2  # Threads だけ（作成と確定）
    assert post.publish(p) == [] and len(calls) == 2  # 2回目は関所で止まる
    for k in post.X_KEYS:
        env.setenv(k, "k")
    assert post.publish(p) == [] and len(calls) == 3  # あとから X を足しても、X だけに出る


def test_refused_can_retry_but_unknown_never_reposts(env):
    for k in post.X_KEYS:
        env.setenv(k, "k")
    p = post.compose(site(), "tomorrow", at("2027-01-01T18:40"))
    calls = []

    def fail(err):
        def f(*a):
            calls.append(1)
            raise err
        return f

    env.setattr(post, "http", fail(RuntimeError("HTTP 403 no credits")))
    assert post.publish(p) == ["x"]  # 断られた：失敗として知らせ、次の回でまた試す
    env.setattr(post, "http", fail(urllib.error.URLError("timed out")))
    assert post.publish(p) == [] and len(calls) == 2  # 出たか分からない
    assert post.publish(p) == [] and len(calls) == 2  # 出し直さない


def test_neta_goes_to_threads_only_once(env):
    calls = []
    env.setattr(post, "http", lambda m, url, *a: calls.append(url) or {"id": "1"})
    for k in ("THREADS_TOKEN", *post.X_KEYS):
        env.setenv(k, "k")
    items = json.load(open(os.path.join(ROOT, "content/threads/neta.json"), encoding="utf-8"))
    assert len({x["id"] for x in items}) == len(items) and all(len(x["text"]) <= 500 for x in items)
    env.chdir(ROOT)
    p = post.compose_neta(items[0]["id"])
    assert post.publish(p) == [] and post.publish(p) == []
    assert len(calls) == 2 and all("threads" in u for u in calls)


def test_morning_neta_one_a_day_and_only_with_go(env, tmp_path):
    calls = []
    env.setattr(post, "http", lambda m, url, *a: calls.append((url, *a)) or {"id": "1"})
    env.setenv("THREADS_TOKEN", "t")
    (tmp_path / "content/threads").mkdir(parents=True)
    (tmp_path / "content/threads/neta.json").write_text(json.dumps(
        [{"id": "a", "text": "未承認"}, {"id": "b", "text": "一つ目", "go": "2027-01-02"}, {"id": "c", "text": "二つ目", "go": "2027-01-03"}]))
    env.chdir(tmp_path)
    assert post.compose_next_neta(at("2027-01-02T00:10")) is None  # 夜中の公開では出さない
    assert post.compose_next_neta(at("2027-01-02T12:10")) is None
    assert post.compose_next_neta(at("2027-01-01T08:40")) is None  # go の日より前は出さない
    p = post.compose_next_neta(at("2027-01-02T07:45"))
    assert p["threads"] == "一つ目" and post.publish(p) == []
    assert calls[0][1]["topic_tag"] == "釣り"
    assert post.compose_next_neta(at("2027-01-02T09:00")) is None  # 同じ日の2本目は出さない
    assert post.compose_next_neta(at("2027-01-03T07:45"))["threads"] == "二つ目"


def test_topic_refused_falls_back(env):
    env.setenv("THREADS_TOKEN", "t")
    calls = []

    def http(m, url, data):
        calls.append(data)
        if "topic_tag" in data:
            raise RuntimeError("HTTP 400 topic")
        return {"id": "1"}

    env.setattr(post, "http", http)
    assert post.publish({"threads": "x", "keys": ["neta-x"]}) == []
    assert len(calls) == 3  # トピックあり（断られた）・なし・確定


def test_catches_without_size_and_count_are_left_out():
    d = site(2)
    d["catches"]["2026-12-31"][0].update(species="アイナメ", sizeCm=None, count=None)
    t = post.compose(d, "catches", at("2027-01-01T12:40"))["threads"]
    assert "アイナメ" not in t and "メバル 21cm" in t
