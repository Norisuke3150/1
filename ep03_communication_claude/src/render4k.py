"""Parallel native-4K scene renderer (RS=2 -> 3840x2160).  python3 render4k.py [N_WORKERS] [SID ...]
Video only is re-rendered; frame counts and scene audio come from the finished 1080p build (build/scenes, build/audio),
so the 4K master has exactly the same timeline.  Writes build/scenes_4k/Sxx.mp4."""
import glob
import inspect
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

os.environ.setdefault("RS", "2")
os.environ.setdefault("SCENE_CRF", "10")

from common import ROOT, W, H, RS

SRC = os.path.join(ROOT, "build", "scenes")
SCN = os.path.join(ROOT, "build", "scenes_4k")
AUD = os.path.join(ROOT, "build", "audio")
LOG = os.path.join(ROOT, "build", "render4k_log.jsonl")


def nframes(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets,width,height", "-of", "json", p], capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    return int(s["nb_read_packets"]), s["width"], s["height"]


def job(sid):
    from engine import Engine, render_video
    from scenes_all import SCENE_CLASSES
    n, _, _ = nframes(os.path.join(SRC, f"{sid}.mp4"))
    sc = SCENE_CLASSES[sid](Engine())
    out = os.path.join(SCN, f"{sid}.mp4")
    t0 = time.time()
    if "n" in inspect.signature(render_video).parameters:
        render_video(sc, out, os.path.join(AUD, f"{sid}_preview.wav"), n=n)
    else:
        assert int(round(sc.dur * 30)) == n, (sid, sc.dur, n)
        render_video(sc, out, os.path.join(AUD, f"{sid}_preview.wav"))
    got, w, h = nframes(out)
    ok = got == n and w == int(W * RS) and h == int(H * RS)
    info = dict(sid=sid, ok=ok, frames=got, expected=n, size=f"{w}x{h}", render_sec=round(time.time() - t0, 1))
    with open(LOG, "a") as f:
        f.write(json.dumps(info) + "\n")
    print(json.dumps(info), flush=True)
    return ok


def main():
    os.makedirs(SCN, exist_ok=True)
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    sids = sys.argv[2:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(SRC, "S??.mp4")))
    sids.sort(key=lambda s: -nframes(os.path.join(SRC, f"{s}.mp4"))[0])
    with Pool(nw, maxtasksperchild=1) as p:
        res = p.map(job, sids, chunksize=1)
    print("ALL OK" if all(res) else "FAILED", flush=True)


if __name__ == "__main__":
    main()
