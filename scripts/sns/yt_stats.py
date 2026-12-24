# YouTube チャンネルの全動画の再生数などを集めて data/sns/yt-stats.json に保存する（分析用）
# 取れれば YouTube Analytics（視聴維持・流入元・インプレッションのクリック率）も取る（権限がなければ飛ばす）
import json, os, re, sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(__file__))
from video_post import clean, http  # noqa: E402

tok = http("POST", "https://oauth2.googleapis.com/token", {k: clean(os.environ[v]) for k, v in (("client_id", "YT_CLIENT_ID"), ("client_secret", "YT_CLIENT_SECRET"), ("refresh_token", "YT_REFRESH_TOKEN"))} | {"grant_type": "refresh_token"})
H = {"Authorization": f"Bearer {tok['access_token']}"}
print(f"::notice::scope={tok.get('scope')}")
def get(url):
    try:
        return http("GET", url, None, H)
    except Exception as e:
        print(f"::warning::{url.split('?')[0]}: {str(e)[:300]}")
        return None


ch = get("https://www.googleapis.com/youtube/v3/channels?part=contentDetails,statistics,snippet&mine=true")["items"][0]
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids, tok_p = [], ""
while True:
    r = get(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={up}" + (f"&pageToken={tok_p}" if tok_p else ""))
    ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
    tok_p = r.get("nextPageToken")
    if not tok_p:
        break
vids = []
for i in range(0, len(ids), 50):
    r = get(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id={','.join(ids[i:i + 50])}")
    for v in r.get("items", []):
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"])
        sec = int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0)
        st = v["statistics"]
        vids.append({"id": v["id"], "title": v["snippet"]["title"], "at": v["snippet"]["publishedAt"], "sec": sec,
                     "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0))})
out = {"date": date.today().isoformat(), "channel": {"subs": ch["statistics"].get("subscriberCount"), "views": ch["statistics"].get("viewCount"), "videos": ch["statistics"].get("videoCount")}, "videos": vids}
# YouTube Analytics（権限があれば）
A = "https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE"
d0, d1 = (date.today() - timedelta(days=28)).isoformat(), date.today().isoformat()
for name, q in {
    "by_video": f"&startDate={d0}&endDate={d1}&metrics=views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained&dimensions=video&sort=-views&maxResults=200",
    "traffic": f"&startDate={d0}&endDate={d1}&metrics=views&dimensions=insightTrafficSourceType&sort=-views",
    "creator_type": f"&startDate={d0}&endDate={d1}&metrics=views,averageViewDuration&dimensions=creatorContentType",
    "daily": f"&startDate={d0}&endDate={d1}&metrics=views,subscribersGained&dimensions=day",
}.items():
    r = get(A + q)
    if r:
        out[name] = {"cols": [c["name"] for c in r.get("columnHeaders", [])], "rows": r.get("rows", [])}
# インプレッション数・インプレッションのクリック率（2026-11-30 オーナー「API で確認できないの？」）
# ① Analytics API（reports.query）で取れるか試す ② YouTube Reporting API の「リーチ」レポート（channel_reach_basic_a1）を
#   ジョブで毎日作らせて、できているレポート（CSV）を動画ごとに足し合わせる。権限・API が無効なら警告だけ出して飛ばす
# （① は 2026-11-30 に試して「The query is not supported」だったので外した）
R = "https://youtubereporting.googleapis.com/v1"
try:
    types = [t["id"] for t in (http("GET", f"{R}/reportTypes", None, H).get("reportTypes") or [])]
    print(f"::notice::reporting types={','.join(t for t in types if 'reach' in t) or '(reach なし)'} / {len(types)} types")
    want = [t for t in ("channel_reach_basic_a1",) if t in types]
    jobs = http("GET", f"{R}/jobs", None, H).get("jobs") or []
    for t in want:
        if not any(j["reportTypeId"] == t for j in jobs):
            j = http("POST", f"{R}/jobs", json.dumps({"reportTypeId": t, "name": f"tsuredoki-{t}"}).encode(), H | {"Content-Type": "application/json"})
            print(f"::notice::reporting job created {t} {j.get('id')}")
            jobs.append(j)
    agg, days = {}, set()
    for j in jobs:
        if j.get("reportTypeId") not in want:
            continue
        reps = http("GET", f"{R}/jobs/{j['id']}/reports", None, H).get("reports") or []
        print(f"::notice::reporting {j['reportTypeId']} reports={len(reps)}")
        for rp in reps:
            day = rp.get("startTime", "")[:10]
            if day in days:
                continue  # 同じ日の作り直し（新しい方が先に来る）は1つだけ
            days.add(day)
            # http(raw=True) は with を抜けたあとの閉じた応答を返す（read() が空になる）ので、ここで直接読む
            import gzip, urllib.request
            with urllib.request.urlopen(urllib.request.Request(rp["downloadUrl"], headers=H), timeout=300) as r_:
                b_ = r_.read()
            txt = (gzip.decompress(b_) if b_[:2] == b"\x1f\x8b" else b_).decode("utf-8")
            rows = [l.split(",") for l in txt.strip().splitlines()]
            if not rows:
                continue  # 中身のない日のレポート（その日のインプレッションなし）は飛ばす
            hd = rows[0]
            iv, ii, ic = (hd.index(k) if k in hd else -1 for k in ("video_id", "video_thumbnail_impressions", "video_thumbnail_impressions_ctr"))
            if min(iv, ii, ic) < 0:
                print(f"::warning::reach columns={hd}")
                break
            for row in rows[1:]:
                if len(row) <= max(iv, ii, ic):
                    continue
                a = agg.setdefault(row[iv], {"imp": 0.0, "clk": 0.0, "days": set()})
                im = float(row[ii] or 0)
                a["imp"] += im; a["clk"] += im * float(row[ic] or 0); a["days"].add(day)
    if agg:
        out["ctr_reach"] = {"days": sorted(days), "cols": ["video", "impressions", "ctr", "days"],
                            "rows": sorted(([v, round(a["imp"]), round(a["clk"] / a["imp"], 4) if a["imp"] else 0, len(a["days"])] for v, a in agg.items()), key=lambda x: -x[1])}
except Exception as e:
    print(f"::warning::reporting api: {str(e)[:400]}")
os.makedirs("data/sns", exist_ok=True)
json.dump(out, open("data/sns/yt-stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"::notice::videos={len(vids)} analytics={[k for k in ('by_video', 'traffic', 'creator_type', 'daily', 'ctr_reach') if k in out]}")
