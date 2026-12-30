# トップのダッシュボードとメニューを、スマホと PC の大きさで開いて操作し、動きを確かめる。1つでも外れたら失敗で終わる
import json
import os

from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "https://tsuredoki-kansai.mametarou0510mame.workers.dev")
CHROME = os.environ.get("CHROME")  # 手元の Chrome を使うとき
os.makedirs("shots", exist_ok=True)
bad = []


def ok(cond, what):
    print(("::notice::OK " if cond else "::error::NG ") + what)
    if not cond:
        bad.append(what)


with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
    for name, w, h, mobile, scheme in [("m", 390, 844, True, "light"), ("d", 1280, 900, False, "light"), ("m-dark", 390, 844, True, "dark")]:
        ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=mobile, has_touch=mobile, device_scale_factor=2, locale="ja-JP", timezone_id="Asia/Tokyo",
                            color_scheme=scheme, geolocation={"latitude": 34.70, "longitude": 135.30}, permissions=["geolocation"], service_workers="block")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + "/", timeout=60000)
        pg.wait_for_selector(".pc svg", timeout=20000)
        pg.wait_for_timeout(600)
        pg.screenshot(path=f"shots/home-{name}.png")
        pg.screenshot(path=f"shots/home-{name}-full.png", full_page=True)
        ok(pg.locator(".mp-card:not(.add)").count() == 3, f"{name} 初めての人に見本の3地点が出る")
        ok(pg.locator(".rc li").count() >= 1, f"{name} おすすめ釣り場が出る（{pg.locator('.rc li').count()}件、{pg.locator('.rc h2').inner_text()}）")
        ok(pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name} 横にはみ出さない")
        box = pg.locator(".pc svg").bounding_box()
        ok(box["y"] + 150 < h - (58 if mobile else 0), f"{name} 最初の画面にタイドグラフが入る（y={box['y']:.0f}）")
        # 日付を変える・グラフをなぞる
        ok(pg.locator(".pp-two h3").all_inner_texts() == ["この日の釣りやすさ", "過去の実績"], f"{name} 釣りやすさと過去の実績が並ぶ")
        pg.locator(".pp-days button").nth(2).click()
        ok(pg.locator(".pp-days button").nth(2).get_attribute("aria-pressed") == "true", f"{name} 日付を変えられる")
        pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + 80)
        pg.wait_for_timeout(100)
        ok("潮位" in pg.locator(".pc-read").inner_text(), f"{name} なぞると潮位が出る（{pg.locator('.pc-read').inner_text()!r}）")
        # おすすめから★ → マイ地点に並ぶ
        spot = pg.locator(".rc li a").first.inner_text()
        pg.locator(".rc li .star").first.click()
        pg.wait_for_timeout(700)
        ok(pg.locator(".mp-card:not(.add) b").all_inner_texts() == [spot], f"{name} ★を押すとマイ地点に入る（{spot}）")
        # 潮位地点を名前で追加（気象庁を読めない環境でも「読み込めません」で止まらず動く）
        pg.click(".mp-card.add")
        pg.fill(".ap-find input", "大阪")
        pg.wait_for_selector(".ap-list li")
        pg.screenshot(path=f"shots/home-{name}-add.png")
        pg.locator(".ap-list button", has_text="潮位地点").first.click()
        ok(pg.locator(".ap-list b").first.inner_text().find("大阪") >= 0, f"{name} 名前に合う地点が先に出る")
        pg.click(".sheet[open] .sheet-x")
        pg.wait_for_timeout(1500)
        favs = json.loads(pg.evaluate("localStorage.getItem('tsuredoki:favorites')"))
        ok(len(favs) == 2 and favs[1].startswith("tide:"), f"{name} 潮位地点を追加できる（{favs}）")
        ok(pg.locator(".pp h2").inner_text() in pg.locator(".mp-card.on").inner_text(), f"{name} 追加した地点が開く（{pg.locator('.pp h2').inner_text()}）")
        ok(pg.locator(".pc svg").count() == 1, f"{name} 潮位地点のグラフが出る")
        # 釣りやすさと過去の実績は、どの地点でも同じ2つの枠で並ぶ
        ok(pg.locator(".pp-two h3").all_inner_texts() == ["この日の釣りやすさ", "過去の実績"] and "記録はありません" in pg.locator(".pp-two").inner_text(), f"{name} 潮位地点でも2つの枠が並ぶ")
        pg.screenshot(path=f"shots/home-{name}-tide.png")
        pg.click(".mp-card.add")
        pg.click(".ap-find button")
        pg.wait_for_selector(".ap-list small:has-text('km')")
        pg.keyboard.press("Escape")
        # 開き直しても残る、もう一度★で外れる
        pg.reload()
        pg.wait_for_selector(".pc svg")
        ok(pg.locator(".mp-card:not(.add)").count() == 2, f"{name} 開き直しても残る")
        pg.locator(".pp-head .star").click()
        pg.wait_for_timeout(500)
        ok(pg.locator(".mp-card:not(.add)").count() == 1, f"{name} ★を外すと消える")
        # 壊れた保存データでも開ける
        pg.evaluate("localStorage.setItem('tsuredoki:favorites', JSON.stringify(['nai-spot','nanko-uotsuri-en']))")
        pg.reload()
        pg.wait_for_selector(".mp")
        pg.wait_for_timeout(1200)
        ok("読み込めませんでした" in pg.locator(".pp").inner_text(), f"{name} なくなった釣り場でも止まらない")
        pg.locator(".mp-card").nth(1).click()
        pg.wait_for_selector(".pc svg")
        # サイトに潮位表を置いていない地点は、気象庁から直接読む（気象庁につながる環境だけで確かめる）
        if not CHROME and name == "m":
            pg.evaluate("localStorage.setItem('tsuredoki:favorites', JSON.stringify(['tide:HK']))")
            pg.reload()
            pg.wait_for_selector(".pc svg", timeout=30000)
            ok("函館" in pg.locator(".pp h2").inner_text(), f"{name} 函館（気象庁から読む地点）のグラフが出る")
        # メニュー
        pg.click(".tabbar button" if mobile else ".nav-main button")
        pg.wait_for_timeout(300)
        pg.screenshot(path=f"shots/home-{name}-menu.png")
        pg.click(".sheet[open] a:has-text('ツール一覧')")
        pg.wait_for_url("**/tools/")
        pg.wait_for_timeout(500)
        ok(pg.locator(".sheet[open]").count() == 0 and pg.locator(".tools li").count() >= 4, f"{name} メニューからツールへ行ける")
        pg.screenshot(path=f"shots/tools-{name}.png")
        ok(not errs, f"{name} 画面のエラーなし {errs[:3]}")
        ctx.close()
    # ルアーの泳ぎシミュレーター：型と重さを変えると答えの数字が変わる（3Dが出ない環境でも数字は動く）
    for name, vp in (("m", {"width": 390, "height": 844}), ("d", {"width": 1280, "height": 900})):
        pg = b.new_page(viewport=vp)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + "/tools/lure/")
        pg.wait_for_timeout(2500)
        num = lambda: pg.locator("main strong").first.inner_text()
        before = num()
        pg.click("main button:has-text('ディープ')")
        pg.wait_for_timeout(800)
        ok(num() != before, f"ルアー {name} 型を変えると深さが変わる（{before!r} → {num()!r}）")
        ok(pg.evaluate("document.documentElement.scrollWidth") <= vp["width"], f"ルアー {name} 横にはみ出さない")
        ok(not errs, f"ルアー {name} 画面のエラーなし {errs[:3]}")
        pg.screenshot(path=f"shots/lure-{name}.png")
        pg.close()
    # メニュー・ツールのリンク先がすべてある
    pg = b.new_page()
    pg.goto(BASE + "/tools/")
    links = sorted(set(pg.evaluate("[...document.querySelectorAll('.nav-main a,.tabbar a,.sheet a,.tools a')].map(a => a.getAttribute('href'))")))
    for u in links:
        ok(pg.request.get(BASE + u).status == 200, f"リンク {u}")
    b.close()
if bad:
    raise SystemExit(1)
