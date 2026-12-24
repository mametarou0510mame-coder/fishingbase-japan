# YouTube に長尺動画を投稿する（説明欄に章の目次を入れる）。
#   python scripts/sns/yt_long.py <slug> <mp4> <thumb.jpg> <chapters.txt> [--publish]
import json, re, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from video_post import SITE, clean, http  # noqa: E402
import discuss  # noqa: E402
import voice_credit  # noqa: E402
import affiliate  # noqa: E402
from affiliate import amazon_search_url, rakuten_search_url, tackle_lines  # noqa: E402

CREDIT = "音声合成：VOICEVOX:四国めたん"  # 2026-11-03 から（それより前の動画は voice_credit.credit(slug) で ずんだもん）


ORDER = ["long-shore-jigging", "long-sawara", "long-tachiuo", "long-sabiki", "long-light-game", "long-ika-tako", "long-chinu", "long-big-game", "long-gomoku", "long-basics",
         # 第2弾（釣り場・データ・安全・図鑑）
         # （エリア別の釣り場ガイド4本・海上釣り堀ガイドはオーナー判断で投稿しない）
         "long-weather", "long-calendar", "long-zukan", "long-jiai", "long-family",  # 海上釣り堀ガイドも投稿しない
         # 第3弾（2026-10-26。冬の夜釣りは11〜12月の事故シーズン前に出す）
         "long-month-11",
         # 3DCG（2026-10-28 オーナー Go）
         "cg-teibou-3d", "cg-shokumotsu", "cg-nagare", "cg-kiken", "cg-lure",
         "cg-suion",  # 2026-10-30 冬の水温（3DCG）
         "cg-sawara",  # 2026-10-31 ツレドキアカデミー R6（オーナー OK・臨時投稿）
         "cg-buri",  # 2026-10-31 ツレドキアカデミー R5（オーナー OK、11/1 朝の枠）
         "long-asaichi", "long-ng10", "long-winter-night", "long-keep-rules", "long-quiz30", "long-weekday",
         "cg-tachiuo",  # 2026-11-02 ツレドキアカデミー R1（オーナー OK、11/3 朝の枠）
         "cg-iso", "cg-rantai",  # 2026-11-03 磯場・アカデミー R4 卵胎生（オーナー：即出し。今日の定時投稿はこの2本に置きかえ）
         "cg-jissen-katachi",  # 2026-11-03 見える化 実戦編（L字・船道）。定時タスクで force 投稿
         "cg-gashira", "cg-chinu",  # 2026-11-03 アカデミー R3・R2（オーナー OK、11/4 の 7:17 と 18:17）
         "cg-gear-tackle",  # 2026-11-04 道具紹介【PR】1本目（11/4 夜に force 投稿）。2・3本目は下の HOLD（2日に1本、時刻を決めて slug 指定で出す）
         # 第4弾（2026-11-02。書き出し済み）
         "long-aomono-end", "long-kiken10", "long-kinou",
         "cg-michihiki",  # 2026-11-06 見える化 潮の満ち引き（定時タスクで force 投稿）
         "long-kanji30", "long-issho", "long-dataquiz", "long-iitsutae",
         # 第6弾（2026-11-05。書き出し済み）
         "long-hatsumono", "long-shokuchudoku", "long-kisetsu-quiz", "long-osaka-kobe",  # 2026-11-27 nakama-quiz・shurui・yougo30 は最後に移した
         # 第7弾（2026-11-09。1日1本・高クオリティ。書き出し済み）
         # （long-tsureta-jikan・long-shime は 2026-11-27 に最後へ移した）
         "cg-aori",
         "cg-fune-tachiuo",
         "cg-fune-tairaba", "cg-fune-aomono",
         "cg-surf",  # 2026-11-16 見える化 サーフ（11/13 に書き出しと Blender の冒頭まで済み。オーナー「サーフ出して」→ 11/16 18:17 の枠）
         "cg-fune-mebaru",  # 2026-11-16 船釣り見える化 第4回 船のメバル（オーナー「メバルは明日で」→ 11/17 18:17 の枠）
         "cg-akai",  # 2026-11-17 ツレドキアカデミー R10 海の中で赤は消える？（定期タスク。Blender の冒頭・サムネイル差しかえずみ）
         "cg-kakou",  # 2026-11-17 オーナー「河口はオーダーに入れて」（11/7 制作。見える化 河口と塩水くさび）
         "cg-tetra",  # 2026-11-18 見える化 テトラ帯、どこに投げる？（定期タスク。Blender の冒頭・サムネイル差しかえずみ）
         "cg-iwashi",  # 2026-11-20 ツレドキアカデミー R13 もしもイワシがいなくなったら？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。full 44670344438・最小すきま 1.23m）
         "cg-slope",  # 2026-11-20 見える化 漁港のスロープ、どこに投げる？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。full 44671765398・最小すきま 0.24m）
         "cg-aji",  # 2026-11-21 ツレドキアカデミー R14 もしもアジがいなくなったら？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 44851817112・差しかえ 44869238049・最小すきま 0.754m）
         "cg-nabura",  # 2026-11-23 作り直して出し直し（1回目 JWOl07p4gj0 はオーナーが非公開。ミノーの向き・ブリが水面から出る場面を直した）／2026-11-22 見える化 船のキャスティング、ナブラを見つけたらどうする？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 44967934322・full 44971302967・最小すきま 5.15m）
         "cg-sawara-moshi",  # 2026-11-22 ツレドキアカデミー R15 もしもサワラがいなくなったら？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 44986093157・full 44989380244・最小すきま 1.945m）
         "cg-kaze",  # 2026-11-23 見える化 風の日、釣り場はどう変わる？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 45090512331・full 45093535691・最小すきま 5.233m）
         "cg-hiruyoru",  # 2026-11-23 ツレドキアカデミー R9 魚にも「昼型」と「夜型」がいる？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 45113730520・圧縮 45116205270・full 45116440276（attempt 2）・最小すきま 0.587m）
         "cg-shikai",  # 2026-11-24 見える化 魚からはどこまで見えている？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 45299045780・圧縮 45307006335・full 45303771457・最小すきま 0.379m）
         "cg-nori",  # 2026-11-24 ツレドキアカデミー R11 冬のチヌはノリを食べに来る？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 45329169274・圧縮 45338408379・full 45340723375・最小すきま 1.069m）
         "cg-oto",  # 2026-11-25 見える化（A4） 堤防の足音・話し声は魚に届く？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 45519622908・圧縮 45522481605・full 45523680707・最小すきま 0.526m）
         "cg-katsuo",  # 2026-11-27 ツレドキアカデミー R12 カツオは昼も夜も浅い？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 45935747443・full 45938402827・最小すきま 2.830m）
         "cg-nimaishio",  # 2026-11-27 CG実験 船の仕掛けはどう沈む？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 45936514602・圧縮 45937792161・full 45968639328・最小すきま 0.548m）
         "cg-nayami-tonari",  # 2026-12-02 連載「釣れないのだ。」#1 隣だけ釣れる（オーナー go。公式3Dモデル版。書き出し 46892883297・圧縮 46910734396・Blender 差しかえ 46913439580・8分02秒・ショートなし）
         "cg-ikanago",  # 2026-11-28 ツレドキアカデミー R16 イカナゴは夏、砂の中で眠る？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 46109222828・圧縮 46112150760・full 46112984740・最小すきま 0.231m）
         "cg-tachiuo-kari",  # 2026-11-28 3D タチウオはなぜ立って泳ぐ？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 46204731599・圧縮 46206269802・full 46208088800・最小すきま 0.637m）
         "cg-komase",  # 2026-11-29 特別制作 船のアジ釣りのコマセと同調（オーナー OK。書き出し 46227521324・圧縮・Blender full 46231237049・最小すきま 2.568m）
         "cg-komase2",  # 2026-12-01 作り直し（水中の場面を全部 立体感の絵 dp に。dpOver）。オーナー指示で slug 指定で即投稿。元の回はオーナーが非公開に。ショートなし。書き出し 46455568338・Blender 差しかえ 46469087944
         "cg-tiprun",  # 2026-11-29 特別制作 ティップランエギング（オーナー OK。書き出し 46227524591・圧縮。Blender なし＝three.js の冒頭・サムネ）
         "cg-tiprun2",  # 2026-12-01 作り直し（水中の場面を立体感の絵 tq2_* に。オーナー指示で slug 指定で即投稿。元の回はオーナーが非公開に。ショートなし。書き出し 46460956761・圧縮 46472016408・投稿 46474444023）
         "cg-tairaba-awasenai",  # 2026-11-29 特別制作 タイラバのアタリと合わせ（オーナー OK。書き出し 46227519762・Blender full 46238806418・最小すきま 0.241m）
         "cg-tairaba-awasenai2",  # 2026-11-30 作り直し（見せ場3場面を立体感の絵に。オーナー指示で slug 指定で即投稿。元の回はオーナーが非公開に。ショートなし。書き出し 46414732312・Blender 差しかえ 46425908136）
         "cg-neuo-fuyu",  # 2026-11-29 特別制作 冬の堤防のメバル・ガシラ（オーナー OK・もう少し明るく。書き出し 46227523012・Blender full 46238821958）
         "cg-neuo-fuyu2",  # 2026-12-01 作り直し（水中の8場面を立体感の絵 nw2_* に。オーナー指示で slug 指定で即投稿。元の回はオーナーが非公開に。ショートなし。書き出し 46460708965・Blender 差しかえ 46470275230）
         "cg-shio-tsuki",  # 2026-11-30 見える化 大潮・小潮はなぜ起きる？（3DCG 定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 46330622384・圧縮・full 46334074723・最小すきま 0.711m）
         "cg-hirame-me",  # 2026-11-30 ツレドキアカデミー R17 ヒラメの目は、生まれたときは両側にある？（定期タスク。Blender の冒頭・サムネイル差しかえずみ。書き出し 46355549543・圧縮 46357277720・full 46363248724・最小すきま 0.352m）
         # 2026-11-27 オーナー「long は毎日2本ずつ出していい。順番は任せる。事実の再確認が前提」→ 9本を事実確認して直し、書き出し直した。
         # 季節もの（冬の堤防）を先に。12月の関西は 12/1 から（NOT_BEFORE）。
         "long-fuyu-teibou", "long-hajimete-ichinichi", "long-shime", "long-tsureta-jikan",
         "long-nakama-quiz", "long-shun-quiz"]  # 2026-11-30 オーナー「long の更新はやめよう（再生が伸びない）」→ 未投稿の long-shurui・long-month-12・long-yougo30・long-karei-ainame を列から外した（slug 指定なら出せる）。 # 船釣り見える化 第3・2回（2026-11-12 オーナー：タイラバを今日 11/12 18:17 に、ショートも同時。青物ジギングはそのあと） ／ 2026-11-10 アカデミー R7 ／ 2026-11-11 船釣り見える化 第1回（オーナー指示で当日 force 投稿）
REC = "data/sns/long-posts.json"
PER_DAY = 1  # 3DCG・アカデミー（cg-*）を1日に出す本数（18:17、出せなかった日は 21:17）
LONG_PER_DAY = 1  # 別枠（next-long）の1日の本数。2026-11-30 から「どこに投げる？」（DOKO）を 12:17 に1本（出せなかったら 20:17・23:17）
# 2026-11-30 オーナー：「どこに投げる？」シリーズを週2本（水・土）。「1日に長尺が複数本の日があってもいい。3DCG・アカデミーは削らない」
# → cg-doko-* は ORDER ではなくこの DOKO に入れ、next-long（12:17）で出す。ORDER（18:17 の 3DCG・アカデミー）とは別の枠。
#   投稿日は NOT_BEFORE で決める（水か土）。ショートは long-upload が続けて出す。
DOKO = [
    "cg-doko-massugu",  # 2026-11-30 どこに投げる？ まっすぐな堤防（定期タスク。書き出し 46368963602・圧縮 46373914546。Blender なし＝three.js の上空の冒頭・サムネ）
    "cg-doko-ashimoto",  # 2026-11-30 どこに投げる？ 堤防の足元（定期タスク。書き出し 46420804012・圧縮 46423472978。Blender なし＝three.js の上空の冒頭・サムネ）
    "cg-doko-gyoko",  # 2026-11-30 どこに投げる？ 漁港の中（定期タスク。書き出し 46423291015・圧縮 46426209249。Blender なし＝three.js の上空の冒頭・サムネ）
]
NOT_BEFORE = {  # この日より前は出さない（季節もの）。cg-doko-* は投稿日（水・土）
    "cg-doko-massugu": "2026-12-02",
    "cg-doko-ashimoto": "2026-12-02",
    "cg-doko-gyoko": "2026-12-05",
}


def yt_title(t):
    # 2026-11-01：中身（問い）を先に、シリーズ名【…】は後ろに回す（検索・おすすめで最初に目に入る所を中身にする）
    m = re.match(r"^【([^】]+)】\s*(.+)$", t)
    return f"{m[2]}【{m[1]}】" if m else t


def desc_fit(desc, limit=4950):
    """概要欄は 5000 バイトまで（YouTube Data API。日本語は1文字3バイト）。PR表記を残すため、長すぎるときは
    ①冒頭のあらすじ ②サイトのリンクのまとまり ③道具の行（後ろから）の順に削る"""
    desc = list(desc)
    size = lambda d: len("\n".join(d).encode("utf-8"))  # noqa: E731
    if size(desc) > limit and desc and not desc[0].startswith(("【PR】", "▼")):
        desc = desc[2:] if len(desc) > 2 and desc[1] == "" else desc[1:]
    for head in ("▼この動画のくわしい情報", "▼関西の釣果・潮"):
        if size(desc) <= limit:
            break
        if head in "\n".join(desc):
            i = next(k for k, l in enumerate(desc) if l.startswith(head))
            j = i + 1
            while j < len(desc) and desc[j].startswith("http"):
                j += 1
            desc = desc[:i] + desc[j:]
    while size(desc) > limit:
        idx = [i for i, l in enumerate(desc) if l.startswith("・") and ("\n楽天 " in l or "\nAmazon " in l)]
        if not idx:
            return "\n".join(desc).encode("utf-8")[:limit].decode("utf-8", "ignore")
        desc = desc[: idx[-1]] + desc[idx[-1] + 1 :]
    return "\n".join(desc)


# 自動の列からは出さず、long-upload の slug 指定で出す動画（2026-11-05 オーナー：道具紹介は2日に1本）
HOLD = {"cg-gear-lure", "cg-gear-goods"}  # cg-fune-aomono は 2026-11-14 オーナーOKで HOLD から外した

# 2026-11-23 オーナー：通常の長尺（long-*）も、cg-* が切れた日に自動で出す。ただし投稿前にオーナーが見て OK したものだけ。
# オーナーが動画を見て OK したら、その slug をここに足す（足していない long-* は自動では出ない）
# 2026-11-27 オーナー「long は毎日2本ずつ出していい（事実の再確認が前提）」→ 事実確認して直し、書き出し直した9本
APPROVED = {"long-fuyu-teibou", "long-hajimete-ichinichi", "long-shime", "long-tsureta-jikan", "long-nakama-quiz",
            "long-shun-quiz"}  # 2026-11-30 オーナー：未投稿の long-* は全部止める（long-shurui・long-month-12・long-yougo30 を外した）


def comment_text(src):
    """固定コメント用（オーナーが貼る）：紹介した製品ごとに Amazon のリンクだけ（2026-11-05 オーナー：楽天も入れると長すぎる）"""
    items = src.get("gear") or []
    if not items:
        return ""
    out = ["【PR】この動画で紹介した道具（Amazon）", ""]
    for g in items:
        out += [f"■{g['name']}", amazon_search_url(g["keyword"], force=True, media="youtube"), ""]
    out += ["※アフィリエイトリンクです。番手・重さ・カラーはリンク先で選んでください。楽天市場のリンクはプロフィールのサイト「おすすめ道具」にあります。"]
    return "\n".join(out)


SLOTS = "data/sns/weekly-slots.json"  # 週の投稿枠 {"slots": {"YYYY-MM-DD": "<slug>"}}。書き方は docs/strategy/weekly-slots.md
SLOTS_FROM = "2026-12-06"  # この日から週の投稿枠で出す（12/5 まではこれまでどおり ORDER・DOKO）


KAWA = "data/sns/kawa-slots.json"  # カワドキ（川Ver.）の投稿枠 {"playlist": "<再生リストID>", "slots": {"YYYY-MM-DD": "cg-kawa-<名前>"}}。水・土 12:17


def is_kawa(k):
    """カワドキ（川Ver.）の回か（2026-12-05 オーナー：本家と同じ自動投稿で、本家の長尺 18:17 とは別枠で出す）"""
    return k.startswith("cg-kawa-") or k.startswith("short-cg-kawa-")


def kawa():
    try:
        return json.load(open(KAWA, encoding="utf-8"))
    except FileNotFoundError:
        return {}


def kawa_shorts_yt(today):
    """12:17 に YouTube ショートとして出すカワドキのショート：昨日記録されたカワドキの長尺のうち、short-<slug> があり YouTube にまだ出していないもの"""
    from datetime import date, timedelta
    y = (date.fromisoformat(today) - timedelta(days=1)).isoformat()
    try:
        yt = {p.get("key") for p in json.load(open("data/sns/reels-log.json", encoding="utf-8"))["posts"] if p.get("youtube")}
    except FileNotFoundError:
        yt = set()
    return [f"short-{k}" for k, v in posted().items()
            if is_kawa(k) and v.get("at", "").startswith(y) and os.path.exists(f"content/cg/short-{k}.json") and f"short-{k}" not in yt]


def slots():
    try:
        return json.load(open(SLOTS, encoding="utf-8")).get("slots", {})
    except FileNotFoundError:
        return {}


def posted():
    try:
        return json.load(open(REC, encoding="utf-8"))
    except FileNotFoundError:
        return {}


def shorts_today(today):
    """21:17 に出すショート：今日記録された cg-* の長尺のうち、short-<slug> があってまだ出していないもの（2026-12-05 オーナー）"""
    try:
        reels = {p.get("key") for p in json.load(open("data/sns/reels-log.json", encoding="utf-8"))["posts"]}
    except FileNotFoundError:
        reels = set()
    out = []
    for k, v in posted().items():
        sh = f"short-{k}"
        if k.startswith("cg-") and not is_kawa(k) and v.get("at", "").startswith(today) and os.path.exists(f"content/cg/{sh}.json") and sh not in reels:
            out.append(sh)
    return out


# ── 予約投稿（2026-12-10 オーナー決定）────────────────────────────────
# GitHub の cron が何時間も遅れて日付をまたぎ、翌日の枠を早朝に出してしまった（12/6〜12/9）。
# 公開の時刻は YouTube に任せる：前日のうちに「非公開＋公開予約（publishAt）」で上げておく。
#   本家の長尺＝枠の日 18:17 ／ 本家のショート（YouTube）＝同じ日 21:17
#   カワドキの長尺＝枠の日 12:17 ／ カワドキのショート（YouTube）＝翌日 12:17
# 予約できるのは「今日・明日」の枠だけ。公開時刻を過ぎていたら、今日の枠ならすぐ公開、日付を過ぎた枠は出さない（報告だけ）。
# Instagram は予約できないので、公開時刻を過ぎてから（12時間以内）その場で出す（ig-due）。
from datetime import date as _date, datetime as _dt, timedelta as _td, timezone as _tz  # noqa: E402

JST = _tz(_td(hours=9))
LONG_HM, SHORT_HM, KAWA_HM = "18:17", "21:17", "12:17"
MARGIN = _td(minutes=5)  # 公開予約は少なくともこれだけ先の時刻にする（それより近ければ、今日の枠ならすぐ公開）
IG_WINDOW = _td(hours=12)  # Instagram は公開時刻から12時間以内だけ出す（cron は数時間遅れることがあるので広め。古い回は出さない）


def now_jst():
    """確かめ用に YT_NOW（例 2026-12-10T12:47+09:00）で時刻を差しかえられる"""
    s = os.environ.get("YT_NOW", "").strip()
    return _dt.fromisoformat(s).astimezone(JST) if s else _dt.now(JST)


def at_jst(d, hm):
    return _dt.fromisoformat(f"{d}T{hm}:00+09:00")


def utc_str(t):
    return t.astimezone(_tz.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def reels_posts():
    try:
        return json.load(open("data/sns/reels-log.json", encoding="utf-8"))["posts"]
    except FileNotFoundError:
        return []


def _when(t, d, now):
    """公開予約の時刻（UTC）か、すぐ公開なら ""、出さないなら None"""
    if t - now > MARGIN:
        return utc_str(t)
    if d == now.date().isoformat():
        return ""
    return None


def reserve_longs(now=None):
    """今日・明日の枠の長尺のうち、まだ上げていないもの → [(slug, 公開予約UTC か "")]"""
    now = now or now_jst()
    done, out = posted(), []
    for i in (0, 1):
        d = (now.date() + _td(days=i)).isoformat()
        for slug, hm in ((slots().get(d, ""), LONG_HM), (kawa().get("slots", {}).get(d, ""), KAWA_HM)):
            if not slug or slug in done:
                continue
            import dedupe
            if not dedupe.check("youtube", [slug]):
                print(f"::warning::{slug} は関所の記録で出せません（出し済み・投稿中・取り消し）", file=sys.stderr)
                continue
            if not is_kawa(slug) and any(v.get("at", "").startswith(d) and not v.get("extra") and not is_kawa(k) for k, v in done.items()):
                print(f"::warning::{d} の長尺はもう出ている（または予約済み）ので {slug} は上げません", file=sys.stderr)
                continue
            w = _when(at_jst(d, hm), d, now)
            if w is not None:
                out.append((slug, w))
    return out


def missed_longs(now=None, days=3):
    """日付を過ぎたのに出ていない枠（出さずに報告する）"""
    now = now or now_jst()
    done, out = posted(), []
    for i in range(1, days + 1):
        d = (now.date() - _td(days=i)).isoformat()
        for slug in (slots().get(d, ""), kawa().get("slots", {}).get(d, "")):
            if slug and slug not in done:
                out.append((d, slug))
    return out


NEW_FROM = "2026-12-12"  # 2026-12-11 オーナー：長尺は水・土。ショートは長尺1本につき2本（土の長尺→日・月、水の長尺→木・金の 21:17）


def shorts_of(long_slug):
    """長尺1本のショート（1本目 short-<slug>・2本目 short-<slug>-b）。ファイルがあるものだけ"""
    return [x for x in (f"short-{long_slug}", f"short-{long_slug}-b") if os.path.exists(f"content/cg/{x}.json")]


def _short_plan(d):
    """d の日に公開するショート：[(short-slug, 長尺の slug, 公開時刻, YouTube にも出すか)]"""
    dd = _date.fromisoformat(d)
    out = []
    if d < NEW_FROM:  # 12/11 までの枠：その日の長尺のショートを同じ日の 21:17
        s = slots().get(d, "")
        if s and not is_kawa(s):
            out.append((f"short-{s}", s, at_jst(d, SHORT_HM), True))
        k = kawa().get("slots", {}).get((dd - _td(days=1)).isoformat(), "")
        if k:
            out.append((f"short-{k}", k, at_jst(d, KAWA_HM), True))
        return out
    # 日・木は前の長尺の1本目、月・金は2本目（土の長尺→日・月、水の長尺→木・金）
    back = {6: (1, 0), 0: (2, 1), 3: (1, 0), 4: (2, 1)}.get(dd.weekday())
    if back:
        n, i = back
        s = slots().get((dd - _td(days=n)).isoformat(), "")
        if s and not is_kawa(s):
            sh = [f"short-{s}", f"short-{s}-b"][i]
            if os.path.exists(f"content/cg/{sh}.json"):
                out.append((sh, s, at_jst(d, SHORT_HM), True))
    # カワドキ（土 12:17）のショートは、長尺と同じ日に Instagram だけ（YouTube ショートは本家の長尺からの週4本だけ）
    k = kawa().get("slots", {}).get(d, "")
    if k and os.path.exists(f"content/cg/short-{k}.json"):
        out.append((f"short-{k}", k, at_jst(d, KAWA_HM), False))
    # 火・水・土の Instagram の3Dリール（過去の3D動画から、まだ出していない場面を切り抜いたもの）：data/sns/ig-clips.json
    #   2026-12-14：カワドキのショートが Instagram に出る日（土）は、切り抜きを出さない（Instagram のリールは1日1本）
    c = "" if any(not yt for _s, _f, _t, yt in out) else ig_clips().get(d, "")
    if c and os.path.exists(f"content/cg/{c}.json"):
        out.append((c, "", at_jst(d, SHORT_HM), False))
    return out


IG_CLIPS = "data/sns/ig-clips.json"  # {"slots": {"YYYY-MM-DD": "<content/cg の slug>"}}：Instagram だけに出す3Dリール（火・水・土 21:17）


def ig_clips():
    try:
        return json.load(open(IG_CLIPS, encoding="utf-8")).get("slots", {})
    except FileNotFoundError:
        return {}


def _short_cands(d):
    return [(sh, full, t) for sh, full, t, yt in _short_plan(d) if yt]


def reserve_shorts(now=None):
    """今日・明日に公開する YouTube ショートのうち、長尺を上げ済みでショートはまだ YouTube に上げていないもの → [(short-slug, 公開予約UTC か "")]"""
    now = now or now_jst()
    done = posted()
    import dedupe
    yt = {p.get("key") for p in reels_posts() if p.get("youtube")} | dedupe.used("youtube")
    out = []
    for i in (0, 1):
        d = (now.date() + _td(days=i)).isoformat()
        for sh, full, t in _short_cands(d):
            if sh in yt or full not in done or not os.path.exists(f"content/cg/{sh}.json"):
                continue
            w = _when(t, d, now)
            if w is not None:
                out.append((sh, w))
    return out


def ig_due(now=None):
    """Instagram リールを今出すもの：公開時刻（本家 21:17・カワドキは長尺と同じ 12:17）を過ぎて12時間以内で、
    長尺が上がっていて（切り抜きのリールは長尺なし）、Instagram にまだ出していないもの → [short-slug]"""
    now = now or now_jst()
    done = posted()
    import dedupe
    ig = {p.get("key") for p in reels_posts() if p.get("instagram")} | dedupe.used("instagram")
    out = []
    for i in (0, 1):
        d = (now.date() - _td(days=i)).isoformat()
        for sh, full, t, _yt in _short_plan(d):
            if sh in ig or (full and full not in done) or not os.path.exists(f"content/cg/{sh}.json"):
                continue
            if t <= now < t + IG_WINDOW and (not full or _dt.fromisoformat(done[full].get("at") or "2999-01-01T00:00+09:00") <= now):
                out.append(sh)
    return out


def week_plan(start, days=7):
    """確かめ用：start から days 日分の予定（長尺・カワドキ・ショート・Instagram の3Dリール）"""
    rows = []
    for i in range(days):
        d = (_date.fromisoformat(start) + _td(days=i)).isoformat()
        if slots().get(d):
            rows.append((d, LONG_HM, "youtube", "long", slots()[d]))
        if kawa().get("slots", {}).get(d):
            rows.append((d, KAWA_HM, "youtube", "kawa", kawa()["slots"][d]))
        for sh, full, t, yt in _short_plan(d):
            hm = t.strftime("%H:%M")
            if yt:
                rows.append((d, hm, "youtube", "short", sh))
            rows.append((d, hm, "instagram", "reel", sh))
    return rows


def main():
    if sys.argv[1] == "reserve-longs":
        for m in missed_longs():
            print(f"::warning::{m[0]} の枠の {m[1]} は出ていません（日付を過ぎたので出しません。次の空いている枠へ回してください）", file=sys.stderr)
        for s, w in reserve_longs():
            print(s, w or "NOW")
        return
    if sys.argv[1] == "reserve-shorts":
        for s, w in reserve_shorts():
            print(s, w or "NOW")
        return
    if sys.argv[1] == "week-plan":
        for r in week_plan(sys.argv[2] if len(sys.argv) > 2 else now_jst().date().isoformat(), int(sys.argv[3]) if len(sys.argv) > 3 else 7):
            print(*r)
        return
    if sys.argv[1] == "ig-due":
        print(" ".join(ig_due()))
        return
    if sys.argv[1] == "shorts-today":
        print(" ".join(shorts_today(sys.argv[2])))
        return
    if sys.argv[1] == "kawa-shorts-yt":
        print(" ".join(kawa_shorts_yt(sys.argv[2])))
        return
    if sys.argv[1] == "next-kawa":  # カワドキ：今日の枠（kawa-slots.json）の長尺。今日のカワドキがもう出ていれば空（二重に出さない）
        from datetime import datetime, timedelta, timezone
        done = posted()
        today = os.environ.get("YT_TODAY") or datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")
        if any(is_kawa(k) and v.get("at", "").startswith(today) for k, v in done.items()) and "--force" not in sys.argv:
            print("")
            return
        slot = kawa().get("slots", {}).get(today, "")
        print("" if not slot or slot in done else slot)
        return
    if sys.argv[1] in ("next", "next-long"):  # まだ投稿していない次の動画の slug を出す（その日の上限を超えていれば空）
        # next：3DCG・アカデミー（ORDER の cg-*）を1日 PER_DAY 本（18:17）。next-long：「どこに投げる？」（DOKO の cg-doko-*）を1日 LONG_PER_DAY 本（12:17）。
        # 2026-11-27 オーナー：long は毎日2本。cg-* とは別の枠で出す（cg-* の数には数えない）
        from datetime import datetime, timedelta, timezone
        done = posted()
        today = os.environ.get("YT_TODAY") or datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")  # YT_TODAY は確かめ用
        cg = sys.argv[1] == "next"
        if today >= SLOTS_FROM:
            # 2026-12-03 オーナー：12/6 から週の投稿枠（docs/strategy/weekly-slots.md）。長尺は1日1本・18:17（出せなかったら 21:17）。
            # 今日の slot（data/sns/weekly-slots.json）を出す。slot が無い日だけ ORDER の次の cg-*（在庫の消化）。DOKO の 12:17 枠は使わない。
            if not cg:
                print("")
                return
            # 2026-12-05 オーナー：再試行（20:17・21:17）で二重に出さない。今日の長尺（extra を除く）がもう記録にあれば何も出さない
            if sum(v.get("at", "").startswith(today) and not v.get("extra") and not is_kawa(k) for k, v in done.items()) >= PER_DAY and "--force" not in sys.argv:
                print("")
                return
            slot = slots().get(today, "")
            if slot:
                print("" if slot in done else slot)
                return
            if sum(v.get("at", "").startswith(today) and k.startswith("cg-") and not v.get("extra") and not is_kawa(k) for k, v in done.items()) >= PER_DAY and "--force" not in sys.argv:
                print("")
                return
            left = [s for s in ORDER if s not in done and s not in HOLD and s.startswith("cg-") and not is_kawa(s) and NOT_BEFORE.get(s, "") <= today]
            print(left[0] if left else "")
            return
        mine = (lambda s: s.startswith("cg-") and not s.startswith("cg-doko-")) if cg else (lambda s: s.startswith("cg-doko-"))  # noqa: E731
        # "extra": true の記録（オーナーが例外として出した回）は1日の本数に数えない（2026-11-28 cg-rigan を朝6時に出し、18時の枠もいつもどおり出す）
        if sum(v.get("at", "").startswith(today) and mine(k) and not v.get("extra") for k, v in done.items()) >= (PER_DAY if cg else LONG_PER_DAY) and "--force" not in sys.argv:
            print("")
            return
        left = [s for s in (ORDER if cg else DOKO) if s not in done and s not in HOLD and mine(s) and NOT_BEFORE.get(s, "") <= today]
        print(left[0] if left else "")
        return
    slug, mp4, thumb, chap = sys.argv[1:5]
    publish = "--publish" in sys.argv
    path = f"content/long/{slug}.json"
    if not os.path.exists(path):
        path = f"content/cg/{slug}.json"  # 3DCG 動画
    src = json.load(open(path, encoding="utf-8"))
    gs = [json.load(open(f"content/guides/{g}.json", encoding="utf-8")) for g in src.get("guides", [])]
    chapters = open(chap, encoding="utf-8").read().strip()
    # 2026-11-04 スマホのアプリでは、目次（0:00 …）から後ろの文が概要欄に出ないので、目次はいちばん最後に置く
    desc = [" ".join(src["video"]["scenes"][0]["lines"]), ""]
    if src.get("yt_lead"):  # 説明欄の頭（その回の視聴者に向けた1〜2行と出典。2026-12-11 オーナー：回ごとに作る）
        desc = list(src["yt_lead"]) + [""]
    if src.get("pr"):  # 道具紹介の動画：冒頭で広告であることを示す（ステルスマーケティング規制）
        desc = ["【PR】この動画は広告リンクを含みます。", ""] + desc
    # 2026-11-04 YouTube も Amazon（もしも、a_id 5877693）の提携が承認されたので、楽天と Amazon の両方を出す
    gear = tackle_lines(gs, amazon=True, media="youtube")
    shops = "楽天市場・Amazon"
    if src.get("gear"):  # 動画で紹介した製品（content/long・content/cg の gear）。概要欄は5000字までなので仕様は書かない
        both = [f"・{g['name']}\n楽天 {rakuten_search_url(g['keyword'])}\nAmazon {amazon_search_url(g['keyword'], force=True, media='youtube')}" for g in src["gear"]]
        # 楽天と Amazon の両方だと長すぎるとき（製品が多い動画）は、Amazon だけにして楽天はサイトのページへ
        gear = both if sum(len(x.encode("utf-8")) for x in both) < 3000 else [f"・{g['name']}\nAmazon {amazon_search_url(g['keyword'], force=True, media='youtube')}" for g in src["gear"]]
        shops = "楽天市場・Amazon" if gear is both else "Amazon"
    if gear:
        desc += [f"▼この動画で紹介した道具（{shops}で探す）【PR】"] + gear + ["※アフィリエイトリンクです。価格・在庫はリンク先で。", ""]
        if src.get("gear"):
            desc += [f"▼{'楽天市場のリンク・' if shops == 'Amazon' else ''}仕様と選び方はサイトで（ツレドキ関西 おすすめ道具）", f"{SITE}/gear/shore-jigging/", ""]
    if gs:
        desc += ["▼くわしい解説・道具リスト（初級・中級・上級）"]
        desc += [f"・{g['title']}：{SITE}/guide/{g['slug']}/" for g in gs]
    if src.get("links"):
        desc += ["▼この動画のくわしい情報（ツレドキ関西）"] + [f"{SITE}{u}" for u in src["links"]]
    desc += ["", "▼関西の釣果・潮・今日の釣れる時間（ねらい目）", f"{SITE}/"]
    if slug in discuss.LONG:
        desc += discuss.caption(discuss.LONG[slug])
    desc += ["", "※このチャンネルはアフィリエイト広告（楽天アフィリエイト・Amazonアソシエイト）を掲載しています。Amazonのアソシエイトとして、当チャンネルは適格販売により収入を得ています。"]
    tagline = "#カワドキ #川釣り #釣り #関西釣り #ツレドキ関西" if is_kawa(slug) else "#釣り #釣り初心者 #関西釣り #堤防釣り #ツレドキ関西"
    desc += ["", voice_credit.credit(slug), "", tagline, "", "▼目次", chapters]
    base_tags = ["カワドキ", "川釣り", "釣り", "関西 釣り", "ツレドキ", "ツレドキ関西"] if is_kawa(slug) else ["釣り", "釣り初心者", "関西 釣り", "堤防釣り", "釣り方", "ツレドキ関西"]
    tags = base_tags + [t for g in gs for t in g["targets"][:2]] + src.get("tags", [])
    meta = {
        "snippet": {"title": (src.get("yt_title") or yt_title(src["title"]))[:100], "description": desc_fit(desc), "tags": tags[:25], "categoryId": "26", "defaultLanguage": "ja", "defaultAudioLanguage": "ja"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
    }
    # 2026-11-28 オーナー：API で上げた動画は Studio の「アップロードのデフォルト設定」（収益化オンなど）が効かず、
    # 公開した時点で収益化がオフになっている。収益化は API では切り替えられないので、時刻を決めて出すときは
    # 「非公開＋予約公開（publishAt）」で先に上げ、公開までに Studio で収益化をオンにできるようにする。
    pub_at = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--publish-at=")), os.environ.get("YT_PUBLISH_AT", "")).strip()
    if pub_at:
        meta["status"] = {"privacyStatus": "private", "publishAt": pub_at, "selfDeclaredMadeForKids": False}
        print(f"::notice::予約公開 {pub_at}（それまでは非公開。Studio で収益化をオンにしておく）")
    com = comment_text(src)
    if com:
        os.makedirs("data/sns/yt-comments", exist_ok=True)
        open(f"data/sns/yt-comments/{slug}.txt", "w", encoding="utf-8").write(com + "\n")
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(f"## 固定コメント（貼りつけ用）\n```\n{com}\n```\n")
    print(meta["snippet"]["title"])
    print(meta["snippet"]["description"])
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(f"## {meta['snippet']['title']}\n```\n{meta['snippet']['description']}\n```\n")
    if not publish:
        return
    cid, csec, rtok = (clean(os.environ.get(k)) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    tok = http("POST", "https://oauth2.googleapis.com/token", {"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"})["access_token"]
    size = os.path.getsize(mp4)

    def upload():
        try:
            r = http("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(),
                     {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)}, raw=True)
            f = open(mp4, "rb")
            return http("PUT", r.headers["Location"], f.read(), {"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})["id"]
        except RuntimeError as e:
            if "uploadLimitExceeded" in str(e):
                print("::warning::YouTube の1日の投稿上限に達したため、次の回に投稿します")
                return None
            raise

    import dedupe  # 投稿の関所（2026-12-11）：同じ slug・同じタイトルの動画があれば上げない
    vid = dedupe.run("youtube", [slug], meta["snippet"]["title"], upload, kind="long")
    if not vid:
        return
    print(f"::notice::youtube ok {vid}")
    try:  # サムネイルは電話番号の確認が済んだチャンネルだけ設定できる
        with open(thumb, "rb") as f:
            http("POST", f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", f.read(), {"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"})
        print("::notice::thumbnail ok")
    except Exception as e:
        print(f"::warning::サムネイルを設定できませんでした（電話番号の確認が必要な場合があります）: {e}")
    rec = posted()
    from datetime import datetime, timedelta, timezone
    rec[slug] = {"youtube": vid, "at": datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="minutes")}
    if is_kawa(slug):
        rec[slug]["kawa"] = True
        pl = kawa().get("playlist", "")
        if pl:  # 再生リスト「カワドキ｜川シリーズ」に足す（できなくても投稿は成功扱い）
            try:
                http("POST", "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet",
                     json.dumps({"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).encode(),
                     {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"})
                print("::notice::カワドキの再生リストに追加しました")
            except Exception as e:
                print(f"::warning::再生リストに追加できませんでした（Studio で手で追加してください）: {str(e)[:200]}")
    if pub_at:  # 予約公開：at は公開される時刻（日本時間）。毎朝のお知らせ・PDCA は at を読む
        rec[slug]["publish_at"] = pub_at
        rec[slug]["at"] = _dt.fromisoformat(pub_at.replace("Z", "+00:00")).astimezone(JST).isoformat(timespec="minutes")
        rec[slug]["scheduled"] = True
    os.makedirs(os.path.dirname(REC), exist_ok=True)
    json.dump(rec, open(REC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
