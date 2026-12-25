# 他チャンネルの「伸びている型」を調べる（分析用・読むだけ）。2026-11-30 オーナー：「どこに投げる」で100万回を目指して PDCA。
# YouTube Data API（チャンネルの鍵。読み取りだけ）で、キーワードごとに再生数の多い動画を集め、data/sns/yt-research.json に保存する。
#   python scripts/sns/yt_research.py "キーワード1" "キーワード2" ...（なければ既定のキーワード）
# search.list は1回100ユニット。投稿の枠を食わないよう、1回の実行は15キーワードまで。
import json, os, re, sys, urllib.parse
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from video_post import clean, http  # noqa: E402

DEFAULT = ["釣り どこに投げる", "釣れるポイント 見つけ方 堤防", "釣り 水中映像 堤防", "テトラ 釣り ポイント", "潮目 釣り", "サーフ 離岸流 釣り",
           "漁港 釣り ポイント", "釣り 3D 解説", "釣り 海の中 どうなっている", "釣れない理由 釣り", "足元 釣り 堤防", "釣り 地形 ドローン"]
qs = sys.argv[1:] or DEFAULT
tok = http("POST", "https://oauth2.googleapis.com/token", {k: clean(os.environ[v]) for k, v in (("client_id", "YT_CLIENT_ID"), ("client_secret", "YT_CLIENT_SECRET"), ("refresh_token", "YT_REFRESH_TOKEN"))} | {"grant_type": "refresh_token"})
H = {"Authorization": f"Bearer {tok['access_token']}"}
G = "https://www.googleapis.com/youtube/v3/"
found, by_q = {}, {}
for q in qs[:15]:
    p = urllib.parse.urlencode({"part": "snippet", "q": q, "type": "video", "order": "viewCount", "maxResults": 25, "regionCode": "JP", "relevanceLanguage": "ja"})
    try:
        r = http("GET", G + "search?" + p, None, H)
    except Exception as e:
        print(f"::warning::search {q}: {str(e)[:300]}")
        continue
    by_q[q] = [i["id"]["videoId"] for i in r.get("items", [])]
    for i in r.get("items", []):
        found[i["id"]["videoId"]] = {"channel": i["snippet"]["channelTitle"], "channel_id": i["snippet"]["channelId"]}
ids = list(found)
vids = []
for k in range(0, len(ids), 50):
    r = http("GET", G + "videos?part=snippet,statistics,contentDetails&id=" + ",".join(ids[k:k + 50]), None, H)
    for v in r.get("items", []):
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"])
        sec = int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0)
        st = v["statistics"]
        th = v["snippet"].get("thumbnails", {})
        vids.append({"id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"], "at": v["snippet"]["publishedAt"][:10], "sec": sec,
                     "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0)),
                     "thumb": (th.get("high") or th.get("medium") or th.get("default") or {}).get("url"),
                     "q": [q for q, l in by_q.items() if v["id"] in l]})
chs = sorted({v["channel_id"] for v in found.values()})
subs = {}
for k in range(0, len(chs), 50):
    r = http("GET", G + "channels?part=statistics&id=" + ",".join(chs[k:k + 50]), None, H)
    for c in r.get("items", []):
        subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
for v in vids:
    v["subs"] = subs.get(found[v["id"]]["channel_id"])
vids.sort(key=lambda v: -v["views"])
path = "data/sns/yt-research.json"
old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"runs": []}
old["runs"].append({"date": date.today().isoformat(), "queries": qs[:15], "videos": vids})
json.dump(old, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(vids)} videos")
