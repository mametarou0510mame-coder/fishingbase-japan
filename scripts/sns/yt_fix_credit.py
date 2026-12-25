# 説明欄の「音声合成：VOICEVOX:四国めたん」を、台本（content/cg/<slug>.json）の voice_credit に直す（2026-12-25 オーナー「なおして」）
#   SLUGS=cg-a,cg-b APPLY=1 python scripts/sns/yt_fix_credit.py   （APPLY=1 のときだけ更新。説明欄のこの1行だけを変える）
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from video_post import clean, http  # noqa: E402

WRONG = "音声合成：VOICEVOX:四国めたん"
KEEP = ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage")
API = "https://www.googleapis.com/youtube/v3/videos?part=snippet"


def fix(desc, credit):
    """説明欄の、まちがったクレジットの行だけを置きかえる（ほかの行はそのまま）"""
    return "\n".join("音声合成：" + credit if ln.strip() == WRONG else ln for ln in desc.split("\n"))


def main():
    tok = http("POST", "https://oauth2.googleapis.com/token", {k: clean(os.environ[v]) for k, v in (("client_id", "YT_CLIENT_ID"), ("client_secret", "YT_CLIENT_SECRET"), ("refresh_token", "YT_REFRESH_TOKEN"))} | {"grant_type": "refresh_token"})["access_token"]
    h = {"Authorization": f"Bearer {tok}"}
    posts = json.load(open("data/sns/long-posts.json", encoding="utf-8"))
    get = lambda v: http("GET", f"{API},status&id={v}", None, h)["items"][0]  # noqa: E731
    line = lambda d: " / ".join(x for x in d.split("\n") if "VOICEVOX" in x)  # noqa: E731
    for slug in [s.strip() for s in os.environ["SLUGS"].split(",") if s.strip()]:
        vid = posts[slug]["youtube"]
        credit = json.load(open(f"content/cg/{slug}.json", encoding="utf-8"))["voice_credit"]
        v = get(vid)
        sn, old = v["snippet"], v["snippet"]["description"]
        new = fix(old, credit)
        if new == old or os.environ.get("APPLY") != "1":
            print(f"::notice::{slug} {vid} 今：{line(old)} → {'直す所なし' if new == old else line(new)}")
            continue
        http("PUT", API, {"id": vid, "snippet": {k: sn[k] for k in KEEP if k in sn} | {"description": new}}, h)
        c = get(vid)
        same = all(c["snippet"].get(k) == sn.get(k) for k in KEEP) and c["status"].get("publishAt") == v["status"].get("publishAt") and c["status"]["privacyStatus"] == v["status"]["privacyStatus"]
        print(f"::notice::{slug} {vid} 更新ずみ：{line(c['snippet']['description'])}／説明欄 {'OK' if c['snippet']['description'] == new else 'ちがう'}／題名・タグ・公開設定 {'そのまま' if same else '変わった'}（{c['status']['privacyStatus']} {c['status'].get('publishAt', '')}）")


if __name__ == "__main__":
    main()
