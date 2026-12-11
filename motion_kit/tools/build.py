"""motion_kit build: timeline → pre-QA → parallel frame capture (+ motion blur) → 3-track audio → mux → post-QA.

usage: python3 build.py <episode_config.json> [--jobs 4] [--skip-render] [--strict]

episode config keys:
  name, root (episode dir holding audio/ and script.json), scene (scene .js), out_dir, build_dir,
  from / to (cue ids, optional), tail, title_hold, moods (section → mood), data ([[key, file]] for maps)
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import qa_pre  # noqa: E402
import timeline  # noqa: E402


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd)[:200], flush=True)
    subprocess.run(cmd, check=True, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--skip-render", action="store_true"); ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    C = json.load(open(a.config, encoding="utf-8"))
    cdir = os.path.dirname(os.path.abspath(a.config))
    P = lambda k: os.path.join(cdir, C[k]) if not os.path.isabs(C[k]) else C[k]  # noqa: E731
    root, B, OUT = P("root"), P("build_dir"), P("out_dir")
    os.makedirs(B, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    t_start = time.time()

    # 1) timeline
    script = json.load(open(os.path.join(root, "script.json"), encoding="utf-8"))
    tl = timeline.build(script, root, C.get("from"), C.get("to"), tail=C.get("tail", 3.0), fps=C.get("fps", 24),
                        title_hold=C.get("title_hold", 0.0))
    tlp = os.path.join(B, "timeline.json")
    json.dump(tl, open(tlp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"timeline: {len(tl['cues'])} cues, {tl['total']:.2f}s @ {tl['fps']}fps", flush=True)
    cfgp = os.path.join(B, "runtime_cfg.json")
    data = [[k, "file://" + (v if os.path.isabs(v) else os.path.join(KIT, v))] for k, v in C.get("data", [])]
    json.dump({"data": data}, open(cfgp, "w"))
    cap = ["node", os.path.join(KIT, "render", "capture.mjs"), "--tl", tlp, "--scene", P("scene"), "--cfg", cfgp]

    # 2) pre-render QA
    qp = os.path.join(B, "qa_pre.json")
    run(cap + ["--qa", qp])
    r = qa_pre.check(json.load(open(qp)))
    print("QA-PRE", "PASS" if not r["warn"] else f"WARN ({len(r['warn'])})", json.dumps(r["stats"]), flush=True)
    for w in r["warn"]:
        print("  WARN", w)
    for w in r["note"]:
        print("  note", w)
    json.dump(r, open(os.path.join(B, "qa_pre_report.json"), "w"), ensure_ascii=False, indent=1)
    if a.strict and r["warn"]:
        sys.exit("pre-render QA failed (--strict)")

    # 3) frames → chunks (parallel browsers)
    nfr = round(tl["total"] * tl["fps"])
    ch = os.path.join(B, "chunks"); os.makedirs(ch, exist_ok=True)
    if not a.skip_render:
        for f in os.listdir(ch):
            os.remove(os.path.join(ch, f))
        step = (nfr + a.jobs - 1) // a.jobs
        jobs = [(i, i * step, min(nfr, (i + 1) * step)) for i in range(a.jobs) if i * step < nfr]
        with ThreadPoolExecutor(len(jobs)) as ex:
            list(ex.map(lambda j: run(cap + ["--from", str(j[1]), "--to", str(j[2]), "--out", os.path.join(ch, f"c_{j[0]:03d}.mp4")]), jobs))
        print(f"frames done in {time.time() - t_start:.0f}s", flush=True)

    # 4) audio (needs the event log from pre-QA)
    mp = os.path.join(B, "moods.json")
    json.dump(C.get("moods", {"default": "neutral"}), open(mp, "w", encoding="utf-8"), ensure_ascii=False)
    ad = os.path.join(B, "audio")
    run([sys.executable, os.path.join(HERE, "audio_mix.py"), "--tl", tlp, "--root", root, "--events", qp, "--moods", mp, "--outdir", ad])

    # 5) mux
    lst = os.path.join(ch, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.join(ch, f)}'\n" for f in sorted(os.listdir(ch)) if f.endswith(".mp4")))
    ts = time.strftime("%Y%m%d_%H%M%S")
    out = os.path.join(OUT, f"{C['name']}_{ts}.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(ad, "mix.wav"), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out])
    prev = out.replace(".mp4", "_確認用.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "26",
         "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", prev])

    # 6) post-export QA
    run([sys.executable, os.path.join(HERE, "qa_post.py"), out, os.path.join(B, "qa_post")])
    print(json.dumps({"out": out, "preview": prev, "seconds": round(time.time() - t_start)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
