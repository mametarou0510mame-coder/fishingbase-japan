# 動画ごとの音声合成のクレジット（2026-11-03 から 四国めたん。それより前に作った動画は ずんだもん）
import json, os

_L = None


def credit(slug=None):
    global _L
    if _L is None:
        try:
            _L = set(json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "data", "voice-legacy.json"), encoding="utf-8"))["slugs"])
        except Exception:
            _L = set()
    # 2026-12-05 カワドキ（cg-kawa-*）は台本の voice_credit（冥鳴ひまり・玄野武宏）を使う
    # 2026-12-25 カワドキ以外も、台本に voice_credit があればそれを使う（青山龍星の回が 四国めたん になっていた）
    if slug:
        for d in ("cg", "long"):
            f = os.path.join(os.path.dirname(__file__), "..", "..", "content", d, f"{slug.removeprefix('short-')}.json")
            if os.path.exists(f):
                vc = json.load(open(f, encoding="utf-8")).get("voice_credit")
                if vc:
                    return "音声合成：" + vc
    name = "ずんだもん" if slug and slug in _L else "四国めたん"
    return f"音声合成：VOICEVOX:{name}"
