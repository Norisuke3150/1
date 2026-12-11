"""ep08 audio assembly per assets/audio_mapping.txt -> build/audio/{pre,main}.wav + build/plan.json
Clip = one narration paragraph (N1-01 …) or one D/S file. Each clip is levelled to -17.5 LUFS and limited to -1.5 dBTP before
placing (clips < 3 s are measured on their voiced part). 20 ms fades at every cut. Silences per the mapping."""
import json, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
import audio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets", "audio")
SR = 24000
LUFS, TP = -17.5, -1.5
BD = json.load(open(os.path.join(ROOT, "build", "bounds.json")))
S = json.load(open(os.path.join(ROOT, "script.json")))
LINES = [dict(l, cut=c["cut_id"], sec=s["section_id"]) for s in S["sections"] for c in s["cuts"] for l in c["lines"]]
B = {d["line_id"]: d for v in BD.values() for d in v["lines"]}
METER = pyln.Meter(SR)
FADE = 0.02

# silences parsed from assets/audio_mapping.txt: PRE[ref] (無音（前）), POST[ref] (無音（後）),
# INNER[line_id] = ("add", s) natural pause + s (段落内の後出し) / ("set", s) pause of exactly s (段落内の切り替え)
import re
PRE, POST, INNER = {}, {}, {}
_cur = None
_ns = lambda t: re.sub(r"\s", "", t)
for ln in open(os.path.join(ROOT, "assets", "audio_mapping.txt"), encoding="utf-8"):
    m = re.match(r"\s*\d+\. \[([^\]]+)\]", ln)
    if m:
        _cur = m.group(1); continue
    m = re.search(r"無音（前）([\d.]+)秒", ln)
    if m and _cur:
        PRE[_cur] = float(m.group(1))
        m2 = re.search(r"無音（後）([\d.]+)秒", ln)
        if m2:
            POST[_cur] = float(m2.group(1))
    m = re.search(r"段落内の切り替え：「(.*?)」と「.*」のあいだに無音 ([\d.]+)秒", ln) or re.search(r"段落内の後出し：「(.*)」のあとに無音 ([\d.]+)秒", ln)
    if m:
        snip = _ns(m.group(1))
        cand = [l for l in LINES if l["audio_ref"] == _cur and _ns(l["tts_text"]).endswith(snip)]
        assert len(cand) == 1, (_cur, snip, [c["line_id"] for c in cand])
        INNER[cand[0]["line_id"]] = ("set" if "切り替え" in ln else "add", float(m.group(2)))
HOLD = {l["audio_ref"]: l["subtitle_hold_sec"] for l in LINES if l.get("subtitle_only")}
PRE_OP, TAIL = 0.6, 2.5
BLOCK = {"s0": 1, "s1": 2, "s2": 3, "s3": 4, "s4": 5, "s5": 6}


def clip_file(ref):
    return f"ep8_narr_{ref[1]}" if ref[0] == "N" else f"ep8_{ref}"


_src = {}


def src(name):
    if name not in _src:
        x, sr = sf.read(os.path.join(A, name + ".wav")); assert sr == SR
        _src[name] = x
    return _src[name]


def measure(x):
    d = len(x) / SR
    if d >= 3.0:
        return METER.integrated_loudness(x)
    hop = int(0.01 * SR); n = len(x) // hop
    e = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1) + 1e-12))
    v = np.concatenate([x[i * hop:(i + 1) * hop] for i in range(n) if e[i] > -40]) if (e > -40).any() else x
    reps = int(np.ceil(1.6 * SR / max(1, len(v))))
    return METER.integrated_loudness(np.tile(v, reps))


def fade(y):
    f = int(FADE * SR)
    if len(y) > 2 * f:
        y = y.copy(); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y


def items():
    """consecutive lines with the same audio_ref -> one clip"""
    out = []
    for l in LINES:
        if out and out[-1]["ref"] == l["audio_ref"] and out[-1]["sec"] == l["sec"]:
            out[-1]["lines"].append(l)
        else:
            out.append(dict(ref=l["audio_ref"], sec=l["sec"], lines=[l]))
    return out


def render_clip(it):
    """-> list of ("audio", array, [(line_id, t0, t1) rel]) / ("gap", s) pieces, levelled as one clip"""
    x = src(clip_file(it["ref"]))
    ls = it["lines"]
    lead, tail = (0.04, 0.12) if it["ref"][0] == "N" else (0.08, 0.22)     # D/S files are whole takes: keep their soft edges
    a0 = max(0.0, B[ls[0]["line_id"]]["st"] - lead)
    a1 = min(len(x) / SR, B[ls[-1]["line_id"]]["en"] + tail)
    whole = x[int(a0 * SR):int(a1 * SR)]
    g = audio.db(LUFS - measure(whole))
    segs, cur = [], [ls[0]]
    for p, q in zip(ls, ls[1:]):
        if p["line_id"] in INNER:
            segs.append((cur, INNER[p["line_id"]])); cur = [q]
        else:
            cur.append(q)
    segs.append((cur, None))
    pieces = []
    for k, (grp, rule) in enumerate(segs):
        s0 = a0 if k == 0 else B[grp[0]["line_id"]]["st"] - 0.04
        if rule is None:
            s1 = a1
        else:
            nxt = segs[k + 1][0][0]["line_id"]
            s1 = min(B[grp[-1]["line_id"]]["en"] + 0.12, B[nxt]["st"] - 0.04)
        y = fade(x[int(s0 * SR):int(s1 * SR)] * g)
        y = audio.limiter(y, ceil_db=TP - 0.2) if audio.true_peak_db(y) > TP - 0.2 else y
        pieces.append(("audio", y, [(l["line_id"], B[l["line_id"]]["st"] - s0, B[l["line_id"]]["en"] - s0) for l in grp]))
        if rule:
            nat = B[segs[k + 1][0][0]["line_id"]]["st"] - B[grp[-1]["line_id"]]["en"]
            pieces.append(("gap", max(0.0, (nat - 0.16) + rule[1]) if rule[0] == "add" else rule[1]))
    return pieces, round(20 * np.log10(g), 2)


def build(secs, head, tail):
    out, lines, marks, report = [np.zeros(int(head * SR))], [], {}, []
    t = head
    for it in items():
        if it["sec"] not in secs:
            continue
        first_of_block = it["sec"] not in marks
        pre = PRE.get(it["ref"], 0.35)
        if first_of_block and it["sec"] != "s0":
            pre = max(0.0, pre - head) if not marks else pre
        if first_of_block:
            marks[it["sec"]] = t + pre
        out.append(np.zeros(int(round(pre * SR)))); t += int(round(pre * SR)) / SR
        if it["ref"] in HOLD:          # subtitle-only lines: each held for its own seconds, 0.4 s between lines
            for k, l0 in enumerate(it["lines"]):
                if k:
                    g = int(round(0.4 * SR)); out.append(np.zeros(g)); t += g / SR
                n = int(round(l0["subtitle_hold_sec"] * SR))
                lines.append(dict(line_id=l0["line_id"], speaker=l0["speaker"], cut=l0["cut"], sec=l0["sec"], ref=it["ref"], t0=round(t, 3), t1=round(t + n / SR, 3)))
                out.append(np.zeros(n)); t += n / SR
            continue
        pieces, gdb = render_clip(it)
        if it["ref"] in POST:
            pieces = pieces + [("gap", POST[it["ref"]])]
        report.append((it["ref"], gdb))
        for p in pieces:
            if p[0] == "gap":
                n = int(round(p[1] * SR)); out.append(np.zeros(n)); t += n / SR; continue
            _, y, ls = p
            for lid, a, b in ls:
                L = next(l for l in LINES if l["line_id"] == lid)
                lines.append(dict(line_id=lid, speaker=L["speaker"], cut=L["cut"], sec=L["sec"], ref=it["ref"], t0=round(t + a, 3), t1=round(t + b, 3)))
            out.append(y); t += len(y) / SR
    out.append(np.zeros(int(tail * SR)))
    return np.concatenate(out), lines, marks, report


def main():
    os.makedirs(os.path.join(ROOT, "build", "audio"), exist_ok=True)
    plan = {}
    for part, secs, head, tail in (("pre", ["s0"], 0.0, PRE_OP), ("main", ["s1", "s2", "s3", "s4", "s5"], 0.5, TAIL)):
        x, lines, marks, rep = build(secs, head, tail)
        sf.write(os.path.join(ROOT, "build", "audio", f"{part}.wav"), x, SR, subtype="PCM_16")
        plan[part] = dict(dur=len(x) / SR, lines=lines, sections=marks)
        print(part, round(len(x) / SR, 2), "s", len(lines), "lines  LUFS", round(METER.integrated_loudness(x), 2),
              "TP", round(audio.true_peak_db(x), 2), "  gains dB min/max", min(g for _, g in rep), max(g for _, g in rep))
    assert len([l for p in plan.values() for l in p["lines"]]) == len(LINES)
    json.dump(plan, open(os.path.join(ROOT, "build", "plan.json"), "w"), ensure_ascii=False, indent=1)


main()
