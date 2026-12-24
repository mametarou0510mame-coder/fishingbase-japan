# アフィリエイトリンク（lib/affiliate.ts と同じ形）。ID はリンクに載る公開情報。
import urllib.parse

RAKUTEN_AFFILIATE_ID = "5898e85a.312d89ad.5898e85b.c7f5d2cd"


def rakuten_search_url(keyword, short=True):
    """short=True は概要欄用の短い形（検索語を二重にエンコードせず、スマホ用の m= も付けない）"""
    if short:
        target = f"https://search.rakuten.co.jp/search/mall/{keyword.replace(' ', '+')}/"
        return f"https://hb.afl.rakuten.co.jp/hgc/{RAKUTEN_AFFILIATE_ID}/?pc={urllib.parse.quote(target, safe=':/+')}"
    target = f"https://search.rakuten.co.jp/search/mall/{urllib.parse.quote(keyword)}/"
    q = urllib.parse.quote(target, safe="")
    return f"https://hb.afl.rakuten.co.jp/hgc/{RAKUTEN_AFFILIATE_ID}/?pc={q}&m={q}"


def tackle_lines(guides, limit=6, amazon=False, media="instagram"):
    """ガイドの初級の道具を重複なしで、楽天市場の検索リンクつきの行にする
    amazon：Amazon のリンクも付けるか。もしもアフィリエイトの Amazon は媒体ごとの提携（a_id が媒体ごとにちがう）"""
    out, seen = [], set()
    for g in guides:
        for it in g["tackle"][0]["items"]:
            if it["name"] in seen or not it.get("keyword"):
                continue
            seen.add(it["name"])
            amz = amazon_search_url(it["keyword"], force=True, media=media) if amazon else None
            out.append(f"・{it['name']}（{it['spec']}）\n楽天 {rakuten_search_url(it['keyword'])}" + (f"\nAmazon {amz}" if amz else ""))
            if len(out) >= limit:
                return out
    return out


# Amazon（もしもアフィリエイト経由）。a_id は媒体ごと：Instagram 5858728（11/2 承認）、YouTube 5877693（11/4 承認）、
# サイトは lib/affiliate.ts のホームページ用 5873643（11/3 承認）
MOSHIMO_AMAZON = {"a_id": "5858728", "p_id": "170", "pc_id": "185", "pl_id": "4062"}
MOSHIMO_A_ID = {"instagram": "5858728", "youtube": "5877693"}
# 2026-11-11 からアソシエイト直接（トラッキングID。公開情報）。媒体ごとにIDを分けたら、ここだけ変える
AMAZON_ASSOCIATE_TAG = {"instagram": "tsuredoki-ig-22", "youtube": "tsuredoki-yt-22"}
AMAZON_TAG = ""  # 互換のため。サイトでの提携が承認されるまで空（空の間は Amazon のリンクを出さない）


# 製品ページ（dp/ASIN）が確かめられたものは、検索ではなく製品ページへ（リンクが半分くらいの長さになる）
# 2026-11-05 Amazon の検索結果で確かめた製品ページ。番手・重さ・カラーをページで選ぶ「各種」のページもある
# 25 カルディア LT4000-CXH とアシストフックは 2026-11-05 にオーナーが ASIN を指定
AMAZON_ASIN = {
    # 2026-12-07 船のうえから cg-fune-sawara の固定コメント用。Amazon の製品ページを検索で確かめた
    "ダイワ リアルブレードTG 30g": "B0BZVN4234",
    "アズーロ バレットブレード 20g/30g/40g": "B0C5WK6Y1V",
    # 2026-12-03 釣れないのだ。#2 アタリがあるのに掛からない（cg-nayami-kakaranai）の固定コメント用。Amazon の製品ページを検索で確かめた
    "オーナー 投カワハギ五目 H-221": "B000RXB9M8",
    "オーナー 喰わせハゲ交換鈎（糸付）33301": "B000AR24GQ",
    "ハヤブサ 瞬貫カワハギ ビーズ式 速掛カワハギ鈎": "B0FSBKSS97",
    # 2026-12-01 釣れないのだ。#1 隣だけ釣れる（cg-nayami-tonari）の固定コメント用。Amazon の製品ページを検索で確かめた
    "ハヤブサ シーガー 小アジ専科 HS135": "B000BSDEYK",
    "ハヤブサ 蓄光スキンサビキ 堤防小アジ五目 HS401": "B000AR6QD8",
    "ハヤブサ 上カゴ飛ばしサビキセット リアルアミエビ": "B00GAUMX0O",
    "ナカジマ ファミリーサビキ釣り上カゴセット NO.8232": "B011QCZ9O2",
    "マルキュー アミ姫 300g": "B07HFH3FNY",
    "シマノ 17 ホリデー磯（サビキ釣り）": "B08GKMDW37",
    "ダイワ 20 レブロス LT2500D": "B08236JNZJ",
    "ダイワ 活かし水汲みバケツ": "B08W31THBF",
    # 2026-11-30 大潮・小潮のしくみ（cg-shio-tsuki）の固定コメント用。Amazon の製品ページを検索で確かめた
    "カシオ G-SHOCK G-LIDE GWX-5600-1JF（タイドグラフ・ムーンデータ）": "B003O68EMS",
    "カシオ プロトレック アングラーライン PRT-B70YT-1JF": "B099YMQN6S",
    # 2026-11-29 船のアジのコマセと同調（cg-komase）の固定コメント用。メーカーの製品ページで実在を確かめ、ASIN は Amazon の検索結果で照合（バルケッタは既存の行）
    "ダイワ アナリスター ライトアジ 170": "B0CSYNWPMQ",
    "シマノ 19 ライトゲーム SS TYPE64 MH195": "B08GLGXSP1",
    "ダイワ ライトゲーム IC 150-DH": "B09RQW757C",
    "ヤマシタ ライトビシ アミ 40号": "B00D2D131C",
    "ヤマシタ クリーンビシ アミ 80": "B00D2D0Q8S",
    "ダイワ 快適職人船サビキSS": "B0CCTZ8MDT",
    "ハヤブサ 船サビキ アジ・イサキ SS300": "B000AR6QEM",
    "ダイワ 快適アジビシ仕掛け 速攻": "B0CXDTYCHC",
    "ダイワ DF-2608 インフレータブルライフジャケット": "B096MB99VW",
    # 2026-11-29 冬の堤防のメバル・ガシラ（cg-neuo-fuyu）の固定コメント用。メーカーの公式ページで実在を、Amazon の製品ページを検索で確かめた
    "シマノ 23 ソアレ BB S76L-S": "B0CG1KTRDD",
    "シマノ 21 ナスキー C2000SHG": "B09BFN4DKS",
    "ダイワ 月下美人 SWライトジグヘッドSS": "B00BKVTM5W",
    "ダイワ 月下美人 ビームスティック 1.5インチ": "B0CGHBJST3",
    "ダイワ 月下美人 つゆかぜ 50S": "B0DDVNZ8MY",
    "バリバス アバニ ライトゲーム スーパープレミアムPE X4": "B091V7KFDV",
    "バリバス ライトゲーム ショックリーダー フロロカーボン": "B0BS8LM2VF",
    "ハヤブサ 直撃 穴撃ちブラクリ ドロップストライク": "B00M4Q5GZM",
    # 2026-11-29 船のティップランエギング（cg-tiprun）の固定コメント用。Amazon の製品ページを検索で確かめた
    "ヤマシタ エギ王 TR（ティップラン）": "B0HJH32GTL",
    "ダイワ エメラルダス ボートRV 3.5号": "B09FJKSW92",
    "ヤマシタ エギ王 TRシンカー 10g": "B07W9KK6BF",
    "シマノ 23 セフィア BB ティップエギング R-S66M-S": "B0CG57YH6W",
    "シマノ 23 セフィア SS C3000SDHHG": "B0CG58RZ62",
    # 2026-11-29 タチウオの狩り（cg-tachiuo-kari）の固定コメント用。Amazon の製品ページを検索で確かめた
    "ダイワ 快適堤防タチウオ仕掛ケ 移動式2本針 M": "B002OATBMM",
    "冨士灯器 超高輝度電気ウキ FF-B": "B010LRHUVI",
    "がまかつ ドラゴンライズ 堤防タチウオテンヤ ワイヤーアシスト": "B08678WDGR",
    "オンスタックルデザイン タチウオワインドセット WS-T17": "B075TWSZYL",
    "メジャークラフト ジグパラ ワインドスリムヘッド": "B07N1RQGXQ",
    # 2026-11-27 船の仕掛けの沈み方（cg-nimaishio）の固定コメント用。Amazon の製品ページを検索で確かめた
    "TSUNEYA 六角おもり 40号 6個": "B09J2P3LZ6",
    "TSUNEYA 六角おもり 80号 3個": "B08VN2XNJQ",
    # 2026-11-25 堤防の足音・話し声（cg-oto）の固定コメント用。Amazon の製品ページを検索で確かめた
    "黒鯛工房 黒鯛師 THEヘチセレクションXT": "B0CZWSWJ39",
    "黒鯛工房 SELECTION ヘチリール": "B0F66RFLJ4",
    "黒鯛工房 THE黒鯛 ヘチ・落し込みライン 2号": "B001HY99GY",
    "がまかつ 落し込みサポートフック": "B09Q4FMS89",
    # 魚の視界（cg-shikai、2026-11-24。製品ページを検索で確かめた）
    "ジャッカル ビンビン玉 スライド 100g": "B00JZ8IP6E",
    "よつあみ 鯛ラバ カスタム PE ラッシュボーン WX8 200m": "B09H674DVN",
    "シーガー グランドマックスFX 60m": "B0CGL5CL6M",
    # 船のメバル（cg-fune-mebaru、2026-11-16。製品ページを検索で確かめた）
    "ハヤブサ 船極メバル・アジ きらめき MIXサバ皮レインボー": "B002NPJMJK",
    "シマノ 20 シーマイティ X TYPE64 30-270": "B084NY88X2",
    "シマノ 21 バルケッタ 100DH-HG": "B09BFNX9H7",
    "TSUNEYA 六角おもり 30号 8個": "B08VNWHYKD",
    "ダイワ ショアジギングX 96M": "B09SG5ZZ1V",
    "メジャークラフト クロスライド XR3-962M": "B0FF8NXZRR",
    "シマノ ナスキー C5000XG": "B0G4LYCZ58",
    "ダイワ レガリス LT4000-CXH": "B0CCRB536X",
    "シマノ コルトスナイパーBB S96M": "B08ZSWCG84",
    "ダイワ ドラッガーMX 96M": "B0F24F98KD",
    "シマノ ストラディック C5000XG": "B0CGCTHF1T",
    "シマノ コルトスナイパーSS S96M": "B0CS638PVH",
    "シマノ ツインパワーSW 4000XG": "B08ZNS1KDB",
    "よつあみ アップグレードX8 1.5号": "B085J2FG14",
    "シーガー PE X8 1.5号": "B0DPCYPJKZ",
    "バリバス ショックリーダー フロロカーボン 8号": "B07L5W2JLB",
    "ジグパラ 40g": "B0GGMHDQ3Q",
    "ダイワ サムライジグR 40g": "B0BVRPZ6KQ",
    "ジャッカル ビッグバッカージグ 40g": "B07YN8289M",
    "撃投ジグ レベル 40g": "B0055A3IYK",
    "ジャックアイ マキマキ サゴシスペシャル": "B09Z1LCYNS",
    "ダイワ TGベイト 45g": "B003VCL6BG",
    "ムーチョルチア 35g": "B06W9JBZ55",
    "ライフジャケット 桜マーク タイプA": "B09WV3NF12",
    "メジャークラフト ランディングセット 500": "B0BDRL3VFK",
    "スミス イージーフィッシュグリップ22": "B085C8WL33",
    "スミス ロングフォーセップ 250mm": "B00IM3BI2Q",
    "ダイワ カルディア LT4000-CXH": "B0DTYKNCLL",
    "シャウト ツインアシスト 43-TA": "B000AQZAYA",  # シャウト! 43-TA ツインアシスト
    # 2026-11-12 アオリイカ（cg-aori）の固定コメント用。商品名と ASIN は Amazon の商品ページ名を検索結果で確かめた
    "ヤマシタ エギ王K ベーシック 3.5号 軍艦グリーン": "B0DSV5ZJYV",
    "シマノ セフィア G5 0.6号 200m": "B010WDZDZ6",
    "サンライン ソルティメイト エギリーダーBS": "B09KNWJZ3V",
    "ダイワ エメラルダス イカシメFL 170": "B0FDB1NJBM",
    "ジャッカル バンブルズジグ セミロング 150g": "B09QHPTPC1",  # 2026-11-15 オーナー愛用・ストーリーで紹介
    # 2026-11-11 船のタチウオ（cg-fune-tachiuo）の固定コメント用。Amazon の製品ページを検索で確かめた
    "ダイワ 船タチウオテンヤSS 40号": "B0D22M6114",
    "シマノ サーベルマスター 船テンヤ": "B07TDRJ4PN",
    "ジャッカル アンチョビメタル タイプ1 160g": "B00ZQJ0J9W",
    "シマノ サーベルマスター エクスチューン テンヤ": "B0D9GTRVDR",
    "シマノ プレイズ 600": "B0DBH1JW2L",
    "ダイワ 23 レオブリッツ 200J": "B0C9M1763N",
    "シマノ 21 バルケッタ 300PG": "B09BFNX9H7",
    "ダイワ ライトゲームRX IC 200": "B0FWB5CM6C",
    "よつあみ スーパージグマンX8 2号 200m": "B07L5GP9F5",
    # 2026-11-11 船の青物ジギング・タイラバ（cg-fune-aomono / cg-fune-tairaba）の固定コメント用。Amazon 検索で製品ページを確かめた
    "シマノ グラップラーBB タイプJ": "B08ZT3SW92",
    "シマノ 24 ストラディックSW 4000HG": "B0D7C2HHV8",
    "ダイワ 紅牙 ベイラバーフリー": "B08DDPKP4H",
    "シマノ 21 炎月BB B69ML-S": "B08ZST3XC1",
    "シマノ 19 炎月CT 150HG": "B0CLRBG1Q6",
    # 2026-11-13 サーフ（cg-surf）の固定コメント用。Amazon の製品ページを検索で確かめた
    "シマノ 22 ネッサ BB S100MH+": "B0BPWWQGHG",
    "シマノ 熱砂 スピンビーム 32g": "B071SDW9XQ",
    "ダイワ フラットジャンキー ロデム4 28g": "B09X7SN764",
    "DUO ビーチウォーカー ハウル 21g": "B079L7XNHQ",
    "ジェントス ヘッドライト VA-05D": "B0B8YJMHHX",
    # 2026-11-18 テトラ帯（cg-tetra）の固定コメント用。Amazon の製品ページを検索で確かめた
    "シマノ 25 ソルティーアドバンス ロックフィッシュ S83MH": "B0FH9MFPVW",
    "シマノ 17 セドナ C3000HG": "B01MSBA4ZA",
    "ダイワ SWライトジグヘッドSS ロックフィッシュ": "B09HL3P4ZC",
    "エコギア グラスミノーM": "B0BS8HCZ33",
    "シーガー グランドマックスFX ショックリーダー": "B0DVH5V5LK",
    "ダイワ フィッシングシューズ スパイクフェルト": "B0BP7Z5C31",
    "ダイワ 23 BG SW 4000D-CXH": "B0BT2QGSND",  # 2026-11-18 オーナー依頼のリンク（番手はページで選べる）
    # 2026-11-20 漁港のスロープ（cg-slope）の固定コメント用。Amazon の製品ページを検索で確かめた
    "ダイワ 月下美人 アジングジグヘッド": "B0B92Q84YF",
    "ダイワ 月下美人 アジングビーム 2インチ": "B01EBQTOLE",
    "シマノ 21 ナスキー C3000HG": "B09BFNZD15",  # 2026-11-20 オーナー「セドナよりナスキー」
    # 2026-11-22 船のキャスティング・ナブラ（cg-nabura）の固定コメント用。Amazon の製品ページを検索で確かめた
    "シマノ オシア シュートジャーク 125SP": "B08YYT1BVH",
    "シマノ 21 グラップラーBB タイプC S710ML": "B09KTHW7M5",
    "ダイワ ソルティガ オーバーゼアー ドリフトフォール 110S": "B01L8PB5JA",
    # 2026-11-29 タイラバの合わせ（cg-tairaba-awasenai）の固定コメント用。メーカーページで実在を確かめ、ASIN は Amazon の検索結果の商品名と URL で照合（Amazon の商品ページは開けなかったので、掲載前に目で確かめる）
    "ダイワ 紅牙X 69MHB-S": "B09R45T8MB",
    "シマノ 25 エンゲツCT 150PG": "B0FBRCKPHG",
    "ダイワ 25 紅牙 RX IC 150PL": "B0F24CCG9X",
    "ジャッカル TGビンビンスイッチ 80g": "B09HM27Q7K",
    "ハヤブサ 無双真鯛フリースライド VSヘッド コンプリートモデル SE170 60g": "B091NK2MC8",
    "シマノ 炎月 バクバクTG": "B0F7VV3CWW",
    "ジャッカル ビンビンスイッチT+ネクタイ マスターカーリー": "B0C13QT7G4",
    "ジャッカル ビンビンフック 無双 ネクタイフックセット 3本鈎": "B0FJSK1KYX",
    "シマノ ラフトエアジャケット VF-053U": "B0DPPFZYGJ",
}


def amazon_search_url(keyword, force=False, media="instagram"):
    """Amazonアソシエイト直接の Amazon リンク（製品ページ dp/ASIN か検索）。force=True は承認済みの媒体（media：instagram / youtube）用"""
    if not (AMAZON_TAG or force):
        return None
    asin = AMAZON_ASIN.get(keyword)
    if asin:
        return f"https://www.amazon.co.jp/dp/{asin}?tag={AMAZON_ASSOCIATE_TAG[media]}"
    return f"https://www.amazon.co.jp/s?k={urllib.parse.quote(keyword)}&tag={AMAZON_ASSOCIATE_TAG[media]}"
