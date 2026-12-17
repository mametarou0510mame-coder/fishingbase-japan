# 3DCG 動画のショート版（縦）を Instagram リールと YouTube ショートに投稿する。
#   python scripts/sns/cg_short.py id <short-slug>          … 投稿ID（cg-<slug>-<日付>）を出す
#   python scripts/sns/cg_short.py publish <short-slug> <id> … 投稿する（動画は public/sns/<id>.mp4 としてサイトに公開済みであること）
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from video_post import SITE  # noqa: E402
import reels
import yt_long  # noqa: E402
import voice_credit  # noqa: E402


def caption(src):
    full = json.load(open("data/sns/long-posts.json", encoding="utf-8")).get(src["full"], {}).get("youtube")
    cap = [src["caption"], ""]
    if src.get("ask"):  # コメントを呼ぶ問いかけ（保存・送る・コメントが、届く人数を増やす）
        cap += [src["ask"], ""]
    if full:
        cap += ["▶ フル版はYouTubeで公開中", f"https://youtu.be/{full}", ""]
    else:
        cap += ["▶ フル版はYouTubeで公開中", "プロフィールのリンク →「YouTube」から見られます", ""]
    cap += ["▼関西の釣果・潮・今日の釣れる時間", "・プロフィールのリンクから", SITE.replace("https://", ""), "", voice_credit.credit(src.get("full")), "", (reels.TAGS + " " + src.get("tags", "")).strip()]  # tags がない回でも止めない（2026-12-17）
    return "\n".join(cap)


def main():
    cmd, slug = sys.argv[1], sys.argv[2]
    src = json.load(open(f"content/cg/{slug}.json", encoding="utf-8"))
    if cmd == "id":
        stem = f"cg-{slug.replace('short-cg-', '')}-"
        if "--existing" in sys.argv:  # サイトに置いてある一番新しい動画を使う
            import re
            # stem のすぐ後ろが日付のものだけ（short-cg-x と short-cg-x-b のような2本目を取りちがえない）
            have = sorted(f[:-4] for f in os.listdir("public/sns") if re.fullmatch(re.escape(stem) + r"\d{4}-\d{2}-\d{2}\.mp4", f))
            if have:
                print(have[-1])
                return
        print(stem + reels.now().strftime("%Y-%m-%d"))
        return
    vid = sys.argv[3]
    plats = sys.argv[sys.argv.index("--platforms") + 1].split(",") if "--platforms" in sys.argv else ["instagram", "youtube"]
    cap = caption(src)
    print(cap)
    url = f"{SITE}/sns/{vid}.mp4"
    cover = f"{SITE}/sns/{vid}.jpg"
    if not reels.wait_url(url):
        # サイトの更新（Cloudflare）が止まっているときのつなぎ（2026-11-29）：
        # GitHub に置いた同じ動画を使う。YouTube は手元のファイルから出すので、サイトに関係なく出す
        raw = "https://raw.githubusercontent.com/mametarou0510mame-coder/fishingbase-japan/main/public/sns"
        print(f"::warning::動画がサイトに公開されていません。GitHub の URL で投稿します: {url}")
        url, cover = f"{raw}/{vid}.mp4", f"{raw}/{vid}.jpg"
    log = reels.load_log()
    rec = {"slot": "cg-short", "key": slug, "id": vid, "at": reels.now().isoformat(timespec="minutes")}
    failed = False
    try:
        ig = reels.ig_reel(url, cover, cap, trial=bool(src.get("trial")), feed=not yt_long.is_kawa(slug), key=slug) if "instagram" in plats else None
        if ig:
            rec["instagram"] = ig
            print(f"::notice::instagram ok {ig}")
    except Exception as e:
        print(f"::error::instagram: {e}")
        failed = True
    try:
        pub_at = os.environ.get("YT_PUBLISH_AT", "").strip()  # 予約公開（long-upload の予約から。空ならすぐ公開）
        yt = reels.yt_short(f"public/sns/{vid}.mp4", yt_long.yt_title(src["title"]), cap, pub_at, key=slug) if "youtube" in plats else None
        if yt:
            rec["youtube"] = yt
            if pub_at:
                rec["youtube_publish_at"] = pub_at
                rec["scheduled"] = True
            print(f"::notice::youtube ok {yt}")
    except Exception as e:
        print(f"::error::youtube: {e}")
        failed = True
    if rec.get("instagram") or rec.get("youtube"):
        log["posts"].append(rec)
        reels.save_log(log)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
