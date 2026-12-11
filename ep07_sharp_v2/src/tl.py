"""Timeline: cues packed from the real WAV lengths (cue gap 0.3 s, block gap 0.6 s), subtitle cards by char ratio,
visual switch times (cue_start / cue_end), visual_steps phases.  Two parts: pre (Cold Open + title card) and main."""
import re
import wave

from common import SCRIPT, wav_path

LEAD = 0.6          # silence before the first cue of each part
CUE_GAP = 0.3
BLOCK_GAP = 0.6
TITLE_HOLD = 3.2    # V013 title card after B001_12 (before the OP)
TAIL = 3.0          # after the last cue (fade to black)


def wav_dur(rel):
    w = wave.open(wav_path(rel))
    return w.getnframes() / w.getframerate()


def build():
    cues = SCRIPT["cues"]
    out, t, part = [], LEAD, "pre"
    parts = {}
    for i, c in enumerate(cues):
        if c["block"] != "B001" and part == "pre":
            parts["pre"] = (0.0, t)
            part, t = "main", LEAD
        d = wav_dur(c["audio_file"])
        lens = [max(1, sum(len(re.sub(r"[、。…―「」？]", "", l)) for l in card)) for card in c["subtitles"]]
        cards, a = [], t
        for k, card in enumerate(c["subtitles"]):
            b = t + d * sum(lens[: k + 1]) / sum(lens)
            cards.append((a, b, card))
            a = b
        e = dict(i=i, id=c["id"], part=part, start=t, end=t + d, dur=d, cards=cards, speaker=c["speaker_id"],
                 section=c["section"], block=c["block"], visuals=c["visuals"], steps=c.get("visual_steps", []))
        out.append(e)
        t += d
        nxt = cues[i + 1] if i + 1 < len(cues) else None
        if nxt is None:
            t += TAIL
        elif nxt["block"] == "B002" and c["block"] == "B001":
            t += TITLE_HOLD
        else:
            t += BLOCK_GAP if nxt["block"] != c["block"] else CUE_GAP
    parts[part] = (0.0, t)
    # subtitle display window: from cue start until the next cue in the same part starts (not across the title hold)
    for k, e in enumerate(out):
        n = out[k + 1] if k + 1 < len(out) else None
        hold = n["start"] if (n and n["part"] == e["part"] and not (e["block"] == "B001" and n["block"] == "B002")) else e["end"] + 0.4
        a, b, card = e["cards"][-1]
        e["cards"][-1] = (a, hold, card)
        e["sub_end"] = hold
    # visual events (per part): (t, vid, cue index)
    vis = {"pre": [], "main": []}
    for e in out:
        for v in e["visuals"]:
            tt = e["start"] if v["timing"] == "cue_start" else e["end"]
            vis[e["part"]].append(dict(t=tt, v=v, cue=e["i"]))
    return dict(cues=out, parts=parts, vis=vis)


TL = build()


if __name__ == "__main__":
    for p, (a, b) in TL["parts"].items():
        print(p, round(b, 2), "s", len(TL["vis"][p]), "visuals")
    print("total content", round(sum(b for a, b in TL["parts"].values()), 2))
