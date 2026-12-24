# 予約中（非公開＋公開予約）の動画の予約を取り消して、非公開のままにする（動画は消さない）。
#   python scripts/sns/yt_unschedule.py <videoId> [<videoId> …]
#   python scripts/sns/yt_unschedule.py --check <videoId> …   読むだけ（今の公開設定・予約時刻・サムネの URL を出す。何も変えない）
# 2026-12-11 オーナー：打ち切りにしたずんだもん #4（cg-nayami-negakari）の予約を取り消す。
# 公開済みの動画（privacyStatus が public）・予約のない動画には何もしない（公開設定は変えない）。
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from video_post import clean, http  # noqa: E402


def main():
    cid, csec, rtok = (clean(os.environ.get(k)) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    tok = http("POST", "https://oauth2.googleapis.com/token", {"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"})["access_token"]
    H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    failed = False
    ids = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--check" in sys.argv:
        os.makedirs("out/yt-check", exist_ok=True)
        for vid in ids:
            items = http("GET", f"https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id={vid}", None, H).get("items", [])
            if not items:
                print(f"::warning::{vid} が見つかりません")
                continue
            st, sn = items[0]["status"], items[0]["snippet"]
            th = sn.get("thumbnails", {})
            url = (th.get("maxres") or th.get("standard") or th.get("high") or {}).get("url", "")
            print(f"::notice::{vid} {st.get('privacyStatus')} publishAt={st.get('publishAt', '-')} thumb={url}（{sn.get('title')}）")
            if url:
                try:
                    import urllib.request
                    urllib.request.urlretrieve(url, f"out/yt-check/{vid}.jpg")
                except Exception as e:
                    print(f"::warning::{vid} サムネを取れません: {e}")
        return
    for vid in ids:
        items = http("GET", f"https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id={vid}", None, H).get("items", [])
        if not items:
            print(f"::error::{vid} が見つかりません")
            failed = True
            continue
        st, title = items[0]["status"], items[0]["snippet"]["title"]
        print(f"::notice::{vid} 今の状態 {st.get('privacyStatus')} publishAt={st.get('publishAt', '-')}（{title}）")
        if st.get("privacyStatus") != "private" or not st.get("publishAt"):
            print(f"::notice::{vid} は予約中ではないので何もしません")
            continue
        body = {"id": vid, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": st.get("selfDeclaredMadeForKids", False),
                                      "embeddable": st.get("embeddable", True), "license": st.get("license", "youtube"),
                                      "publicStatsViewable": st.get("publicStatsViewable", True)}}
        http("PUT", "https://www.googleapis.com/youtube/v3/videos?part=status", json.dumps(body).encode(), H)
        chk = http("GET", f"https://www.googleapis.com/youtube/v3/videos?part=status&id={vid}", None, H)["items"][0]["status"]
        ok = chk.get("privacyStatus") == "private" and not chk.get("publishAt")
        print(f"::{'notice' if ok else 'error'}::{vid} 予約の取り消し {'ok' if ok else '失敗'}：{chk.get('privacyStatus')} publishAt={chk.get('publishAt', '-')}")
        failed |= not ok
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
