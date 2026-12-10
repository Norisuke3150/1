"""ep05 audio assembly per assets/audio_mapping.txt -> build/audio/{pre,main}.wav + build/plan.json
Every clip levelled to -17 LUFS (whole source file), 20 ms fades at every cut, gaps as specified."""
import json, os, difflib
import numpy as np, soundfile as sf, pyloudnorm as pyln

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "audio")
SR = 24000
AL = json.load(open(os.path.join(ROOT, "build", "align.json")))
S = json.load(open(os.path.join(ROOT, "script.json")))
LINES = {l["line_id"]: dict(l, cut=c["cut_id"], sec=s["section_id"]) for s in S["sections"] for c in s["cuts"] for l in c["lines"]}
ORDERED = [l["line_id"] for s in S["sections"] for c in s["cuts"] for l in c["lines"]]
NW = {"s0": "01_intro", "s1": "02_ch1", "s2": "03_ch2", "s3": "04_ch3", "s4": "05_ch4", "s5": "06_outro"}
PUNCT = set("、。「」『』？！…・，．,.?!（）() \n　ー〜―-")
KANJI = {"〇": "0", "一": "1", "二": "2", "三": "3", "四": "4", "五": "5", "六": "6", "七": "7", "八": "8", "九": "9"}
METER = pyln.Meter(SR)
FADE = 0.02
CARD = 2.5          # chapter title card between sections (silent + chapter sting)


def nz(c):
    o = ord(c)
    c = KANJI.get(c, c)
    return chr(o - 0x60) if 0x30A1 <= o <= 0x30F6 else c


def load(path):
    x, sr = sf.read(path)
    assert sr == SR
    return x * 10 ** ((-17.0 - METER.integrated_loudness(x)) / 20)


def bounds(lines_t, sils, dur):
    """lines_t: [(t0,t1)] rough char times -> refined [(start,end)] using the silences between lines."""
    n = len(lines_t)
    st, en = [0.0] * n, [dur] * n
    st[0] = sils[0][1] if sils and sils[0][0] < 0.05 else 0.0
    en[-1] = sils[-1][0] if sils and sils[-1][1] > dur - 0.05 else dur
    for k in range(n - 1):
        a, b = lines_t[k][1], lines_t[k + 1][0]
        cand = [s for s in sils if s[0] >= a - 0.25 and s[1] <= b + 0.45 and s[1] > a]
        if cand:
            s = max(cand, key=lambda s: s[1] - s[0])
            en[k], st[k + 1] = s[0], s[1]
        else:
            m = (a + b) / 2 + 0.1
            en[k], st[k + 1] = m, m
    return list(zip(st, en))


def narr_bounds(wn):
    d = AL["narration"][wn]
    return {l["line_id"]: b for l, b in zip(d["lines"], bounds([(l["t0"], l["t1"]) for l in d["lines"]], d["sils"], d["dur"]))}


def dlg_bounds(clip, ids):
    d = AL["dialogue"][clip]
    ref, own = [], []
    for k, i in enumerate(ids):
        for c in LINES[i]["tts_text"]:
            if c not in PUNCT:
                ref.append(nz(c)); own.append(k)
    hyp = d["chars"]
    sm = difflib.SequenceMatcher(None, ref, [nz(c) for c, _ in hyp], autojunk=False)
    anc = [(-1, 0.0)] + [(b.a + q, hyp[b.b + q][1]) for b in sm.get_matching_blocks() for q in range(b.size)] + [(len(ref), d["dur"])]
    tch = np.interp(np.arange(len(ref)), [a for a, _ in anc], np.maximum.accumulate([t for _, t in anc]))
    lt = [(tch[[j for j, o in enumerate(own) if o == k][0]], tch[[j for j, o in enumerate(own) if o == k][-1]]) for k in range(len(ids))]
    return dict(zip(ids, bounds(lt, d["sils"], d["dur"])))


NB = {wn: narr_bounds(wn) for wn in NW.values()}
SRC = {}


def src(kind, name):
    if (kind, name) not in SRC:
        SRC[(kind, name)] = load(os.path.join(A, kind, name + ".wav"))
    return SRC[(kind, name)]


def rng(a, b):
    i, j = ORDERED.index(a), ORDERED.index(b)
    return ORDERED[i:j + 1]


# sequences (gap seconds from audio_mapping.txt)
D = lambda clip, a, b=None: ("d", clip, rng(a, b or a))
N = lambda a, b=None: ("n", rng(a, b or a))
SEQ = {
    "s0": [.30, D("dlg_01_intro_senpai_akira", "s0_c01_l01", "s0_c01_l03"), .75, N("s0_c02_l01", "s0_c04_l05"), .50],
    "s1": [N("s1_c01_l01", "s1_c05_l02"), .50, D("dlg_02_ch1_miho_akira", "s1_c06_l01", "s1_c06_l02"), .65, N("s1_c06_l03", "s1_c07_l03")],
    "s2": [N("s2_c01_l01", "s2_c02_l04"), .40, D("dlg_03_ch2_ryo_miho", "s2_c02_l05", "s2_c02_l06"), .65, N("s2_c02_l07", "s2_c06_l05"), .50,
           D("dlg_04_ch2_senpai_ryo", "s2_c07_l01", "s2_c07_l02"), .40, N("s2_c07_l03", "s2_c07_l04"), .45,
           D("dlg_04_ch2_senpai_ryo", "s2_c07_l05"), .70, N("s2_c07_l06", "s2_c08_l04")],
    "s3": [N("s3_c01_l01", "s3_c05_l01"), .40, D("dlg_05_ch3_senpai_takuya", "s3_c05_l02", "s3_c05_l03"), .50,
           D("dlg_05_ch3_senpai_takuya", "s3_c06_l01", "s3_c06_l02"), .35, N("s3_c06_l03"), .35, D("dlg_05_ch3_senpai_takuya", "s3_c06_l04"), .35,
           N("s3_c06_l05"), .40, D("dlg_05_ch3_senpai_takuya", "s3_c06_l06", "s3_c06_l08"), .75, N("s3_c07_l01", "s3_c09_l03")],
    "s4": [N("s4_c01_l01", "s4_c03_l06"), .50, D("dlg_06_ch4_takuya_miho", "s4_c04_l01", "s4_c04_l03"), .70, N("s4_c04_l04", "s4_c06_l07")],
    "s5": [N("s5_c01_l01", "s5_c01_l14"), .65, N("s5_c02_l01", "s5_c02_l02"), .50, D("dlg_07a_outro_miho_ryo", "s5_c02_l03", "s5_c02_l05"), .50,
           D("dlg_07b_outro_takuya_miho", "s5_c02_l06", "s5_c02_l09"), .70, D("dlg_07c_outro_senpai_takuya", "s5_c03_l01", "s5_c03_l02"), .80,
           N("s5_c04_l01", "s5_c04_l03"), 2.50],
}
CLIP_IDS = {}
for seq in SEQ.values():
    for it in seq:
        if isinstance(it, tuple) and it[0] == "d":
            CLIP_IDS.setdefault(it[1], []).extend(it[2])
DB = {c: dlg_bounds(c, ids) for c, ids in CLIP_IDS.items()}


def piece(x, a, b):
    i, j = max(0, int(a * SR)), min(len(x), int(b * SR))
    y = x[i:j].copy()
    f = int(FADE * SR)
    if len(y) > 2 * f:
        y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y


def build(sections, cards):
    out, lines, cards_t, t = [], [], [], 0.0
    for si, sec in enumerate(sections):
        if cards:
            cards_t.append((sec, t, t + CARD)); out.append(np.zeros(int(CARD * SR))); t += CARD
        for it in SEQ[sec]:
            if isinstance(it, float):
                out.append(np.zeros(int(it * SR))); t += it; continue
            if it[0] == "n":
                ids = it[1]; x = src("narration", NW[sec]); bd = NB[NW[sec]]; who = "narration"
            else:
                ids = it[2]; x = src("dialogue", it[1]); bd = DB[it[1]]; who = it[1]
            a, b = bd[ids[0]][0] - 0.03, bd[ids[-1]][1] + 0.10
            y = piece(x, a, b)
            for i in ids:
                lines.append(dict(line_id=i, speaker=LINES[i]["speaker"], cut=LINES[i]["cut"], sec=sec, src=who,
                                  t0=round(t + bd[i][0] - a, 3), t1=round(t + bd[i][1] - a, 3)))
            out.append(y); t += len(y) / SR
    return np.concatenate(out), lines, cards_t


def main():
    os.makedirs(os.path.join(ROOT, "build", "audio"), exist_ok=True)
    plan = {}
    for part, secs, cards in (("pre", ["s0"], False), ("main", ["s1", "s2", "s3", "s4", "s5"], True)):
        x, lines, ct = build(secs, cards)
        sf.write(os.path.join(ROOT, "build", "audio", f"{part}.wav"), x, SR, subtype="PCM_16")
        plan[part] = dict(dur=len(x) / SR, lines=lines, cards=ct)
        print(part, round(len(x) / SR, 2), "s", len(lines), "lines", "LUFS", round(METER.integrated_loudness(x), 2))
    missing = set(ORDERED) - {l["line_id"] for p in plan.values() for l in p["lines"]}
    assert not missing, missing
    json.dump(plan, open(os.path.join(ROOT, "build", "plan.json"), "w"), ensure_ascii=False, indent=1)


main()
