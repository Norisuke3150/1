"""Build timeline.json for the motion runtime from script.json + the real WAV lengths.

Cues are packed back to back (cue gap / block gap), subtitle cards are timed by character ratio,
annotations are lifted out of visuals[].annotation, and the cut grammar defaults are written for the scenes:
  jcut  – picture changes this long AFTER the new line starts (audio leads = J-cut)
  lcut  – picture may change this long BEFORE the previous line ends (audio trails = L-cut)

usage: python3 timeline.py --script script.json --root <dir with audio/> --out build/timeline.json
                           [--from B001_01 --to B001_12] [--tail 3.0] [--fps 24]
"""
import argparse
import json
import os
import re
import wave


def wav_dur(path):
    w = wave.open(path)
    return w.getnframes() / w.getframerate()


def build(script, root, first=None, last=None, lead=0.6, cue_gap=0.3, block_gap=0.6, tail=3.0, fps=24,
          jcut=0.2, lcut=0.35, fade=1.6, title_hold=0.0):
    cues = script["cues"]
    ids = [c["id"] for c in cues]
    a = ids.index(first) if first else 0
    b = ids.index(last) if last else len(cues) - 1
    sel = cues[a:b + 1]
    out, t = [], lead
    for i, c in enumerate(sel):
        d = wav_dur(os.path.join(root, c["audio_file"]))
        lens = [max(1, sum(len(re.sub(r"[、。…―「」？！]", "", l)) for l in card)) for card in c["subtitles"]]
        cards, x = [], t
        for k, card in enumerate(c["subtitles"]):
            y = t + d * sum(lens[:k + 1]) / sum(lens)
            cards.append(dict(a=round(x, 4), b=round(y, 4), lines=card))
            x = y
        out.append(dict(id=c["id"], speaker=c["speaker_id"], text=c["display_text"], block=c["block"], section=c["section"],
                        audio=c["audio_file"], start=round(t, 4), end=round(t + d, 4), dur=round(d, 4), cards=cards,
                        visuals=c.get("visuals", []), steps=c.get("visual_steps", [])))
        t += d
        nxt = sel[i + 1] if i + 1 < len(sel) else None
        if nxt is None:
            t += title_hold + tail
        else:
            t += block_gap if nxt["block"] != c["block"] else cue_gap
    # subtitle hold: last card stays until the next line in the same block starts
    for k, e in enumerate(out):
        n = out[k + 1] if k + 1 < len(out) else None
        hold = n["start"] if (n and n["block"] == e["block"]) else e["end"] + 0.5
        e["cards"][-1]["b"] = round(hold, 4)
        e["annotations"] = []
        for v in e["visuals"]:
            if v.get("annotation"):
                ta = e["start"] if v.get("timing") != "cue_end" else e["end"]
                e["annotations"].append(dict(a=round(ta, 3), b=round(max(hold, ta + 2.5), 3), text=v["annotation"]))
    return dict(fps=fps, total=round(t, 4), lead=lead, jcut=jcut, lcut=lcut, fade=fade, cues=out,
                title=script.get("meta", {}).get("title", ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--from", dest="first")
    ap.add_argument("--to", dest="last")
    ap.add_argument("--tail", type=float, default=3.0)
    ap.add_argument("--title-hold", type=float, default=0.0)
    ap.add_argument("--fps", type=int, default=24)
    a = ap.parse_args()
    s = json.load(open(a.script, encoding="utf-8"))
    tl = build(s, a.root, a.first, a.last, tail=a.tail, fps=a.fps, title_hold=a.title_hold)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(tl, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(tl['cues'])} cues, total {tl['total']:.2f}s -> {a.out}")


if __name__ == "__main__":
    main()
