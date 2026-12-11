"""Pre-render quality gate (reads the runtime's qa_pre.json).
  - visual change gaps: no discrete visual event for > 5 s → WARN (> 4 s → note; camera drift alone does not count)
  - slide-ification: on-screen graphic text with > 24 prose chars (digits/units/symbols not counted),
    > 40 chars in total, or > 7 kinetic phrases at once → WARN
  - linear easing found → WARN;  runtime warnings (subtitle > 2 lines / > 18 chars, missing words …) → WARN
usage: python3 qa_pre.py qa_pre.json [--strict]"""
import json
import re
import sys

MAX_GAP, NOTE_GAP, MAX_CHARS, MAX_PROSE, MAX_PHRASES = 5.0, 4.0, 40, 24, 7
NONPROSE = re.compile(r"[0-9０-９,，.．▲△％%・()（）●=＝+\-−→年月期億円万人]")


def check(q):
    out = {"warn": [], "note": []}
    ts = sorted({round(e["t"], 2) for e in q["events"] if e["kind"] in ("visual", "transition") and 0 <= e["t"] <= q["total"]})
    pts = [0.0] + ts + [q["total"]]
    for a, b in zip(pts, pts[1:]):
        if b - a > MAX_GAP:
            out["warn"].append(f"no visual change {a:.1f}s → {b:.1f}s ({b - a:.1f}s)")
        elif b - a > NOTE_GAP:
            out["note"].append(f"long-ish hold {a:.1f}s → {b:.1f}s ({b - a:.1f}s)")
    for s in q["text"]:
        s["prose"] = len(NONPROSE.sub("", "".join(s["items"])))
    bad = [s for s in q["text"] if s["chars"] > MAX_CHARS or s["prose"] > MAX_PROSE or s["phrases"] > MAX_PHRASES]
    for s in bad:
        out["warn"].append(f"too much text at {s['t']:.1f}s: {s['chars']} chars ({s['prose']} prose) / {s['phrases']} phrases {s['items'][:6]}")
    if q["linear"]:
        out["warn"].append(f"linear easing at {q['linear'][:10]}")
    out["warn"] += [f"runtime: {w}" for w in q["warnings"]]
    gaps = [b - a for a, b in zip(pts, pts[1:])]
    out["stats"] = dict(events=len(ts), max_gap=round(max(gaps), 2), mean_gap=round(sum(gaps) / len(gaps), 2),
                        max_chars=max(s["chars"] for s in q["text"]), max_prose=max(s["prose"] for s in q["text"]), transitions=sum(1 for s in q["shots"] if s["trans"] != "cut"),
                        blur_windows=len(q["blur"]))
    return out


if __name__ == "__main__":
    q = json.load(open(sys.argv[1]))
    r = check(q)
    print("QA-PRE", "PASS" if not r["warn"] else f"WARN ({len(r['warn'])})", json.dumps(r["stats"]))
    for w in r["warn"]:
        print("  WARN", w)
    for w in r["note"]:
        print("  note", w)
    json.dump(r, open(sys.argv[1].replace(".json", "_report.json"), "w"), ensure_ascii=False, indent=1)
    if "--strict" in sys.argv and r["warn"]:
        sys.exit(1)
