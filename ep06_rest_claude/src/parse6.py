"""script6.txt (compact transcription of the supplied script.json) -> script.json used by the pipeline."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARS = [dict(seat=1, name="リョウ", color="#3f7fc4", item="丸眼鏡", habit="眼鏡のブリッジを押し上げる"),
         dict(seat=2, name="アキラ", color="#d9603b", item="白い鉢巻", habit="鉢巻の結び目を締め直す"),
         dict(seat=3, name="ミホ", color="#4fa37a", item="黄色の髪留め", habit="髪留めを押さえ直す"),
         dict(seat=4, name="タクヤ", color="#e0b13e", item="緑色の帽子", habit="帽子のつばを引く")]
S = dict(series="4つの席の思考ラボ", episode=6, title="休憩の取り方", characters=CHARS, sections=[])
for ln in open(os.path.join(ROOT, "script6.txt"), encoding="utf-8"):
    ln = ln.rstrip("\n")
    if not ln or ln[0] == "#":
        continue
    head, *rest = [p.strip() for p in ln.split("|")]
    k, *f = head.split()
    if k == "S":
        S["sections"].append(dict(section_id=f[0], title=rest[0], cuts=[]))
    elif k == "C":
        S["sections"][-1]["cuts"].append(dict(cut_id=f[0], shot=f[1], title=rest[0], lines=[]))
    else:
        disp, tts, subs = rest
        S["sections"][-1]["cuts"][-1]["lines"].append(dict(line_id=f[0], speaker=f[1], audio_ref=f[2], display_text=disp, tts_text=tts,
            subtitle_chunks=[dict(lines=c.split("/")) for c in subs.split("//")]))
json.dump(S, open(os.path.join(ROOT, "script.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
L = [l for s in S["sections"] for c in s["cuts"] for l in c["lines"]]
print("cuts", sum(len(s["cuts"]) for s in S["sections"]), "lines", len(L))
for l in L:
    for ch in l["subtitle_chunks"]:
        assert 1 <= len(ch["lines"]) <= 2, l["line_id"]
        for s in ch["lines"]:
            if len(s) > 18: print("LONG", l["line_id"], len(s), s)
    joined = "".join(s for ch in l["subtitle_chunks"] for s in ch["lines"])
    d = l["display_text"].replace("。", "").replace("、", "").replace("　", "")
    if joined.replace("、", "").replace("。", "") != d: print("DIFF", l["line_id"], joined, "|", l["display_text"])
refs = sorted({l["audio_ref"] for l in L})
print(len([r for r in refs if r[0]=="D"]), "D", len([r for r in refs if r[0]=="S"]), "S", len([r for r in refs if r[0]=="N"]), "N")
