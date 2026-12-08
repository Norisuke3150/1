"""Parallel scene renderer.  python3 render4.py [N_WORKERS] [SID ...]
Each scene -> build/scenes/Sxx.mp4 (frame count from timeline4) + build/audio/Sxx.npy (unmastered scene mix),
then an ffprobe check logged to build/render_log.jsonl."""
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

import audio
import timeline4
from common import ROOT
from render import check

SCN_DIR = os.path.join(ROOT, "build", "scenes")
AUD_DIR = os.path.join(ROOT, "build", "audio")
LOG = os.path.join(ROOT, "build", "render_log.jsonl")
FR = timeline4.frames()


def job(sid):
    from engine import Engine, render_video
    from scenes_all import SCENE_CLASSES
    E = Engine()
    sc = SCENE_CLASSES[sid](E)
    n = FR[sid][1]
    mix = audio.scene_audio(sc, n)
    np.save(os.path.join(AUD_DIR, f"{sid}.npy"), mix.astype(np.float32))
    wav = os.path.join(AUD_DIR, f"{sid}_preview.wav")
    audio.write_wav(wav, audio.limiter(mix))
    out = os.path.join(SCN_DIR, f"{sid}.mp4")
    t0 = time.time()
    render_video(sc, out, wav, n=n)
    ok, info = check(out, n)
    info.update(sid=sid, ok=ok, render_sec=round(time.time() - t0, 1), scene_dur=round(sc.dur, 3))
    with open(LOG, "a") as f:
        f.write(json.dumps(info, ensure_ascii=False) + "\n")
    print(json.dumps(info, ensure_ascii=False), flush=True)
    return ok


def main():
    os.makedirs(SCN_DIR, exist_ok=True); os.makedirs(AUD_DIR, exist_ok=True)
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    sids = sys.argv[2:] or [s for s in timeline4.ORDER if s not in ("OP", "ED")]
    sids.sort(key=lambda s: -FR[s][1])
    with Pool(nw) as p:
        res = p.map(job, sids, chunksize=1)
    print("ALL OK" if all(res) else "FAILED", flush=True)


if __name__ == "__main__":
    main()
