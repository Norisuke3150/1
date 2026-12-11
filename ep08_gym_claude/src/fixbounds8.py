"""Manual corrections to build/bounds.json after segalign8 (checked on the energy envelope / ASR of each piece)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "build", "bounds.json")
B = json.load(open(P))
FIX = {("ep8_narr_2", "s1_c09_l01"): dict(en=56.77),          # 「…こんな差もあった。」
       ("ep8_narr_2", "s1_c09_l02"): dict(st=57.72)}          # 「入ってから2〜4か月目。…」 belongs to l02
for (k, lid), v in FIX.items():
    d = next(d for d in B[k]["lines"] if d["line_id"] == lid)
    d.update(v, score=1.0)
json.dump(B, open(P, "w"), ensure_ascii=False, indent=1)
print("fixed", len(FIX))
