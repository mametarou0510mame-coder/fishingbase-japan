# render_cg.py をローカルの Chromium で回すラッパー
import sys, runpy, os
from playwright.sync_api import sync_playwright
import playwright.sync_api as api
orig = api.BrowserType.launch
EXE = os.environ.get("CHROME", "/opt/pw-browsers/chromium")
def launch(self, **kw):
    kw.setdefault("executable_path", EXE)
    return orig(self, **kw)
api.BrowserType.launch = launch
sys.argv = ["render_cg.py"] + sys.argv[1:]
runpy.run_path("scripts/cg/render_cg.py", run_name="__main__")
