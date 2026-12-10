"""Manual corrections to build/bounds.json after segalign7 (checked by ear/ASR on each piece)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "build", "bounds.json")
B = json.load(open(P))
FIX = {("ep7_narr_4", "s3_c02_l05"): dict(en=24.46),          # 「…束の、いちばん下へ」 belongs to l05
       ("ep7_narr_4", "s3_c03_l01"): dict(st=25.56),          # 「昼も抜いた」
       ("ep7_D11", "s5_c04_l01"): dict(en=1.77),              # 「じゃあ、開けようか」
       ("ep7_D11", "s5_c04_l02"): dict(st=2.57)}              # 「全員、だいたい半分じゃん」
for (k, lid), v in FIX.items():
    d = next(d for d in B[k]["lines"] if d["line_id"] == lid)
    d.update(v, score=1.0)
json.dump(B, open(P, "w"), ensure_ascii=False, indent=1)
print("fixed", len(FIX))
