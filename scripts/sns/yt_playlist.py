"""カワドキ（ツレドキ川Ver.）の再生リストを作り、data/sns/kawa-slots.json の playlist に ID を入れる（2026-12-05 オーナー依頼）。
同じ名前の再生リストがすでにあれば作らずに、その ID を使う。カワドキの長尺がすでに出ていれば、それも足す。
  python scripts/sns/yt_playlist.py [--dry]"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from video_post import clean, http  # noqa: E402

TITLE = "カワドキ｜川シリーズ"
DESC = ("ツレドキの川Ver.「カワドキ」。川の中を3DCGでいちばんやさしく見せるシリーズです。毎週水曜・土曜 12:17 に公開。\n"
        "遊漁券・禁漁期・釣り禁止区域は各河川の漁協で確認してください。増水時は川に近づかないでください。")
KAWA = "data/sns/kawa-slots.json"
dry = "--dry" in sys.argv

tok = http("POST", "https://oauth2.googleapis.com/token", {k: clean(os.environ[v]) for k, v in (("client_id", "YT_CLIENT_ID"), ("client_secret", "YT_CLIENT_SECRET"), ("refresh_token", "YT_REFRESH_TOKEN"))} | {"grant_type": "refresh_token"})["access_token"]
H = {"Authorization": f"Bearer {tok}"}
J = H | {"Content-Type": "application/json; charset=UTF-8"}

pid, page = "", ""
while not pid:
    r = http("GET", f"https://www.googleapis.com/youtube/v3/playlists?part=snippet&mine=true&maxResults=50{page}", None, H)
    pid = next((p["id"] for p in r.get("items", []) if p["snippet"]["title"] == TITLE), "")
    if not r.get("nextPageToken"):
        break
    page = f"&pageToken={r['nextPageToken']}"
if pid:
    print(f"::notice::再生リストはすでにあります: {pid}")
elif dry:
    print(f"::notice::（確認だけ）「{TITLE}」を公開で作ります")
    raise SystemExit(0)
else:
    body = {"snippet": {"title": TITLE, "description": DESC, "defaultLanguage": "ja"}, "status": {"privacyStatus": "public"}}
    pid = http("POST", "https://www.googleapis.com/youtube/v3/playlists?part=snippet,status", json.dumps(body).encode(), J)["id"]
    print(f"::notice::再生リストを作りました: {pid} https://www.youtube.com/playlist?list={pid}")
if dry:
    raise SystemExit(0)

k = json.load(open(KAWA, encoding="utf-8"))
k["playlist"] = pid
json.dump(k, open(KAWA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(KAWA, "a", encoding="utf-8").write("\n")

# すでに出ているカワドキの長尺があれば足す（入っているものは足さない）
try:
    posts = json.load(open("data/sns/long-posts.json", encoding="utf-8"))
except FileNotFoundError:
    posts = {}
vids = [v["youtube"] for s, v in posts.items() if s.startswith("cg-kawa-") and v.get("youtube")]
if vids:
    have = {i["contentDetails"]["videoId"] for i in http("GET", f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={pid}", None, H).get("items", [])}
    for v in vids:
        if v not in have:
            http("POST", "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet", json.dumps({"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": v}}}).encode(), J)
            print(f"::notice::{v} を追加しました")
if os.environ.get("GITHUB_STEP_SUMMARY"):
    open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(f"## {TITLE}\nhttps://www.youtube.com/playlist?list={pid}\n")
