# 場面ごとの開始・終了と声のきっかけ（k0, k1…）を出す。使い方：python scripts/cg/tools/timeline_print.py <slug>
import sys, json, runpy
slug = sys.argv[1]
m = runpy.run_path("scripts/cg/render_cg.py", run_name="x")
tl = json.load(open(f"build/video/{slug}/timeline.json", encoding="utf-8"))
T, total = m["build"](tl)
for it in T:
    print(f'{it["start"]:6.1f}-{it["end"]:6.1f} {it["scene"]["type"]:12s} ' + " ".join(f'k{i}={c[0]-it["start"]:.1f}' for i, c in enumerate(it["cues"])))
print("total", total)
