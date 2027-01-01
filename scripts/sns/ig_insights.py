# カルーセルの閲覧数を日別・投稿別に数える（読むだけ。投稿はしない）。このブランチだけの一時的な版
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(__file__))
from video_post import clean, http  # noqa: E402

JST = timezone(timedelta(hours=9))
API = "https://graph.facebook.com/v21.0"


def main():
    uid, tok = clean(os.environ.get("IG_USER_ID")), clean(os.environ.get("IG_TOKEN"))

    def get(path):
        try:
            return http("GET", f"{API}/{path}&access_token={tok}")
        except Exception as e:  # noqa: BLE001
            return {"error": str(e).replace(tok, "***")[:400]}

    def total(metric, a, b, bd):
        r = get(f"{uid}/insights?metric={metric}&period=day&metric_type=total_value&breakdown={bd}&since={int(a.timestamp())}&until={int(b.timestamp())}")
        try:
            return {"/".join(x["dimension_values"]): x["value"] for x in r["data"][0]["total_value"]["breakdowns"][0]["results"]}
        except Exception:  # noqa: BLE001
            return {"error": r.get("error", "no data")}

    now = datetime.now(JST)
    days = [datetime(2026, 11, 1, tzinfo=JST) + timedelta(days=i) for i in range(62)]
    out = {"at": now.isoformat(timespec="minutes"), "account": get(f"{uid}?fields=followers_count,media_count"),
           "online": get(f"{uid}/insights?metric=online_followers&period=lifetime")}
    with ThreadPoolExecutor(4) as ex:
        out["daily"] = dict(zip([d.date().isoformat() for d in days],
                                ex.map(lambda d: total("views", d, d + timedelta(days=1), "media_product_type"), days)))
    cuts = [datetime(2026, 11, 1, tzinfo=JST), datetime(2026, 11, 16, tzinfo=JST), datetime(2026, 12, 1, tzinfo=JST), datetime(2026, 12, 16, tzinfo=JST), datetime(2027, 1, 1, tzinfo=JST)]
    out["follow"] = {a.date().isoformat(): total("views", a, b, "media_product_type,follow_type") for a, b in zip(cuts, cuts[1:])}
    media, after = [], ""
    for _ in range(12):
        r = get(f"{uid}/media?fields=id,timestamp,media_type,media_product_type,caption,like_count,comments_count,children&limit=50{after}")
        if "error" in r:
            out["media_error"] = r["error"]
            break
        media += r.get("data", [])
        cur = r.get("paging", {}).get("cursors", {}).get("after")
        if not cur or not r.get("paging", {}).get("next"):
            break
        after = f"&after={cur}"

    def one(m):
        ins = get(f"{m['id']}/insights?metric=views,reach,saved,shares,follows,profile_visits")
        vals = {d["name"]: d["values"][0]["value"] for d in ins["data"]} if "data" in ins else {"error": ins.get("error")}
        t = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(JST)
        return {"at": t.isoformat(timespec="minutes"), "type": m.get("media_type"), "n": len(m.get("children", {}).get("data", [])),
                "likes": m.get("like_count"), "comments": m.get("comments_count"), "cap": (m.get("caption") or "")[:60], **vals}

    with ThreadPoolExecutor(5) as ex:
        out["media"] = list(ex.map(one, [m for m in media if m.get("media_type") != "VIDEO"]))
    json.dump(out, open("data/sns/ig-insights.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
