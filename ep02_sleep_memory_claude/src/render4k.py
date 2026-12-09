"""Parallel native-4K scene renderer (RS=2 -> 3840x2160).  RS=2 python3 render4k.py [N_WORKERS] [SID ...]
Writes build/scenes_4k/Sxx.mp4 (near-lossless intermediate, SCENE_CRF default 10); the 1080p renders are left as they are."""
import json
import os
import sys
import time
from multiprocessing import Pool

os.environ.setdefault("RS", "2")
os.environ.setdefault("SCENE_CRF", "10")

import audio
from common import ROOT, FPS, W, H, RS
from render import CLIPS, ffprobe

SCN = os.path.join(ROOT, "build", "scenes_4k")
TMP = os.path.join(ROOT, "build", "audio_4k")
LOG = os.path.join(ROOT, "build", "render4k_log.jsonl")


def job(sid):
    from engine import Engine, render_video
    from scenes_all import SCENE_CLASSES
    E = Engine()
    sc = SCENE_CLASSES[sid](E)
    n = int(round(sc.dur * FPS))
    wav = os.path.join(TMP, f"{sid}.wav")
    audio.write_wav(wav, audio.limiter(audio.scene_audio(sc, n)))
    out = os.path.join(SCN, f"{sid}.mp4")
    t0 = time.time()
    render_video(sc, out, wav)
    v = next(s for s in ffprobe(out)["streams"] if s["codec_type"] == "video")
    ok = int(v["nb_read_packets"]) == n and v["width"] == int(W * RS) and v["height"] == int(H * RS)
    info = dict(sid=sid, ok=ok, frames=int(v["nb_read_packets"]), expected=n, size=f'{v["width"]}x{v["height"]}',
                render_sec=round(time.time() - t0, 1))
    with open(LOG, "a") as f:
        f.write(json.dumps(info) + "\n")
    print(json.dumps(info), flush=True)
    return ok


def main():
    os.makedirs(SCN, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    sids = sys.argv[2:] or CLIPS["clip_1"]["scenes"] + CLIPS["clip_2"]["scenes"]
    from engine import Engine
    from scenes_all import SCENE_CLASSES
    E = Engine()
    dur = {s: SCENE_CLASSES[s](E).dur for s in sids}
    sids.sort(key=lambda s: -dur[s])
    with Pool(nw, maxtasksperchild=1) as p:
        res = p.map(job, sids, chunksize=1)
    print("ALL OK" if all(res) else "FAILED", flush=True)


if __name__ == "__main__":
    main()
