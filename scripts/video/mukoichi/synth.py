# 武庫川一文字 完全解説のナレーション（ずんだもん）を作る。出力: out/mukoichi-voice/NN.wav と index.json
import json, os, re, urllib.parse, urllib.request, wave

ENGINE = "http://127.0.0.1:50021"
SPEAKER = 3  # ずんだもん（ノーマル）。この動画はオーナー指定でずんだもん
SPEED = 1.15
READ = [
    (r"武庫川一文字", "むこがわいちもんじ"), (r"一文字", "いちもんじ"), (r"武庫川", "むこがわ"),
    (r"渡船場", "とせんば"), (r"渡船店", "とせんてん"), (r"渡船", "とせん"),
    (r"白灯", "しろとう"), (r"赤灯", "あかとう"), (r"尼崎", "あまがさき"),
    (r"飲ませ", "のませ"), (r"4\.4キロ", "よんてんよんキロ"), (r"警笛", "けいてき"),
    (r"釣れドキ", "つれどき"), (r"船着き場", "ふなつきば"), (r"番号札", "ばんごうふだ"),
    (r"乗船名簿", "じょうせんめいぼ"), (r"通って", "とおって"), (r"魚つり公園", "うおつりこうえん"), (r"出世魚", "しゅっせうお"), (r"足場", "あしば"),
]
def reading(t):
    for p, r in READ:
        t = re.sub(p, r, t)
    return t
def post(path, params, body=None):
    url = f"{ENGINE}{path}?{urllib.parse.urlencode(params)}"
    data = json.dumps(body).encode() if body is not None else b""
    req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()
here = os.path.dirname(__file__)
lines = json.load(open(os.path.join(here, "lines.json"), encoding="utf-8"))
os.makedirs("out/mukoichi-voice", exist_ok=True)
idx = []
for i, l in enumerate(lines):
    q = json.loads(post("/audio_query", {"text": reading(l["text"]), "speaker": SPEAKER}))
    q["speedScale"] = SPEED; q["prePhonemeLength"] = 0.05; q["postPhonemeLength"] = 0.1; q["outputSamplingRate"] = 24000
    out = f"out/mukoichi-voice/{i:02d}.wav"
    open(out, "wb").write(post("/synthesis", {"speaker": SPEAKER}, q))
    with wave.open(out) as w:
        d = w.getnframes() / w.getframerate()
    idx.append({**l, "file": f"{i:02d}.wav", "sec": round(d, 3)})
    print(i, round(d, 2), l["text"])
json.dump(idx, open("out/mukoichi-voice/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
