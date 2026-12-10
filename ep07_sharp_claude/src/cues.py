"""Parse cues.txt -> CUES (list of dicts in playback order)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPR = {"S": "surprise", "A": "calm", "P": "neutral", "H": "happy", "Q": "puzzled", "T": "determined", "-": None}
SPK_CID = {"ao": "ryo", "akadai": "akira", "midori": "miho", "ki": "takuya", "narr": None}


def _load():
    out = []
    for ln in open(os.path.join(ROOT, "cues.txt"), encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln or ln.startswith("#"):
            continue
        cid, spk, ex, vis, subs = ln.split("|")
        cards = [[s.strip() for s in card.split(" / ")] for card in subs.split(" // ")]
        out.append(dict(id=cid, block=cid[:4], spk=spk, cid=SPK_CID[spk], expr=EXPR[ex], code=ex,
                        visuals=[v for v in vis.split(",") if v], cards=cards, file=f"sharp_{cid}_{spk}.wav"))
    return out


CUES = _load()
BY_ID = {c["id"]: c for c in CUES}
