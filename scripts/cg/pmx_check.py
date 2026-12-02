# MMD モデルの確認：正面・横・腕を下ろした絵とテクスチャの読み込み。使い方: python3 scripts/cg/pmx_check.py <pmx の scripts/cg からの相対パス> <出力 png>
import functools, http.server, subprocess, sys, threading, os
from playwright.sync_api import sync_playwright
d = os.path.dirname(os.path.abspath(__file__))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8766), functools.partial(http.server.SimpleHTTPRequestHandler, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
out = sys.argv[2]
cases = [{"cam": [0, 12, 45]}, {"cam": [45, 12, 0]}, {"cam": [0, 12, 45], "rot": {"左腕": [0, 0, -0.6], "右腕": [0, 0, 0.6]}}, {"cam": [45, 12, 0], "rot": {"右腕": [-0.9, 0, 0.3], "左腕": [-0.9, 0, -0.3]}}]
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    p = b.new_page(viewport={"width": 900, "height": 600})
    p.on("console", lambda m: print(m.text) if m.text.startswith(("TEXERR", "MATS")) else None)
    p.goto(f"http://127.0.0.1:8766/pmx_check.html?u={sys.argv[1]}")
    p.wait_for_function("window.ok", timeout=180000)
    fs = []
    for i, o in enumerate(cases):
        p.evaluate("o => window.shot(o)", o)
        fs.append(f"{out}.{i}.png"); p.screenshot(path=fs[-1])
    b.close()
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *sum([["-i", f] for f in fs], []), "-filter_complex", "[0][1][2][3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0", out], check=True)
