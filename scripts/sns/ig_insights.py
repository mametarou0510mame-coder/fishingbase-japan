# 12月の閲覧数（views）を種類別に数える（読むだけ。投稿はしない）。このブランチだけの一時的な版
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(__file__))
from video_post import clean, http  # noqa: E402

JST = timezone(timedelta(hours=9))
API = "https://graph.facebook.com/v21.0"
START, MID, END = (datetime(2026, 12, 1, tzinfo=JST), datetime(2026, 12, 16, tzinfo=JST), datetime(2027, 1, 1, tzinfo=JST))


def main():
    uid, tok = clean(os.environ.get("IG_USER_ID")), clean(os.environ.get("IG_TOKEN"))

    def get(path):
        try:
            return http("GET", f"{API}/{path}&access_token={tok}")
        except Exception as e:  # noqa: BLE001
            return {"error": str(e).replace(tok, "***")[:400]}

    out = {"at": datetime.now(JST).isoformat(timespec="minutes"),
           "account": get(f"{uid}?fields=username,followers_count,media_count"), "account_views": []}
    for a, b in ((START, MID), (MID, END)):
        for bd in ("", "&breakdown=media_product_type", "&breakdown=follow_type"):
            r = get(f"{uid}/insights?metric=views&period=day&metric_type=total_value{bd}&since={int(a.timestamp())}&until={int(b.timestamp())}")
            r.pop("paging", None)
            out["account_views"].append({"from": a.isoformat(), "to": b.isoformat(), "breakdown": bd, "r": r})
    media, after = [], ""
    for _ in range(12):
        r = get(f"{uid}/media?fields=id,timestamp,media_type,media_product_type,caption&limit=50{after}")
        if "error" in r:
            out["media_error"] = r["error"]
            break
        media += r.get("data", [])
        cur = r.get("paging", {}).get("cursors", {}).get("after")
        if not cur or not r.get("paging", {}).get("next") or datetime.strptime(media[-1]["timestamp"], "%Y-%m-%dT%H:%M:%S%z") < datetime(2026, 11, 1, tzinfo=JST):
            break
        after = f"&after={cur}"

    def one(m):
        ins = get(f"{m['id']}/insights?metric=views,reach,saved,shares")
        vals = {d["name"]: d["values"][0]["value"] for d in ins["data"]} if "data" in ins else {"error": ins.get("error")}
        t = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(JST)
        return {"at": t.isoformat(timespec="minutes"), "type": m.get("media_type"), "product": m.get("media_product_type"), "cap": (m.get("caption") or "")[:40], **vals}

    with ThreadPoolExecutor(5) as ex:
        out["media"] = list(ex.map(one, media))
    os.makedirs("data/sns", exist_ok=True)
    json.dump(out, open("data/sns/ig-insights.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
