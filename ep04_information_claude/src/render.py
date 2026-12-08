"""Serial scene renderer.  python3 render.py [SID ...]  (default: every scene in episode order)
Each scene -> build/scenes/Sxx.mp4 (+ build/audio/Sxx.npy, the unmastered scene mix), then an ffprobe check."""
import json
import os
import subprocess
import sys
import time

import numpy as np

import audio
from common import ROOT, SCRIPT, FPS, W, H
from engine import Engine, render_video
from scenes_all import SCENE_CLASSES

ORDER_ALL = ["S01", "S02", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17"]
SCN_DIR = os.path.join(ROOT, "build", "scenes")
AUD_DIR = os.path.join(ROOT, "build", "audio")
LOG = os.path.join(ROOT, "build", "render_log.jsonl")


def ffprobe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries",
                        "stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,nb_read_packets,sample_rate,channels:format=duration",
                        "-of", "json", path], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def check(path, n_frames):
    info = ffprobe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    ok = (v["codec_name"] == "h264" and v["width"] == W and v["height"] == H and v["pix_fmt"] == "yuv420p"
          and v["r_frame_rate"] == f"{FPS}/1" and int(v["nb_read_packets"]) == n_frames
          and a["codec_name"] == "aac" and int(a["sample_rate"]) == 24000 and int(a["channels"]) == 1)
    return ok, {"frames": int(v["nb_read_packets"]), "expected": n_frames, "duration": float(info["format"]["duration"]),
                "video": f'{v["codec_name"]} {v["width"]}x{v["height"]} {v["pix_fmt"]} {v["r_frame_rate"]}',
                "audio": f'{a["codec_name"]} {a["sample_rate"]}Hz ch{a["channels"]}'}


def render_scene(sid, E):
    sc = SCENE_CLASSES[sid](E)
    n = int(round(sc.dur * FPS))
    mix = audio.scene_audio(sc, n)
    np.save(os.path.join(AUD_DIR, f"{sid}.npy"), mix.astype(np.float32))
    tmp_wav = os.path.join(AUD_DIR, f"{sid}_preview.wav")
    audio.write_wav(tmp_wav, audio.limiter(mix))          # scene-level preview audio only
    out = os.path.join(SCN_DIR, f"{sid}.mp4")
    t0 = time.time()
    render_video(sc, out, tmp_wav)
    ok, info = check(out, n)
    info.update(sid=sid, ok=ok, render_sec=round(time.time() - t0, 1))
    with open(LOG, "a") as f:
        f.write(json.dumps(info, ensure_ascii=False) + "\n")
    print(json.dumps(info, ensure_ascii=False), flush=True)
    if not ok:
        raise SystemExit(f"ffprobe check failed for {sid}")


def main():
    os.makedirs(SCN_DIR, exist_ok=True); os.makedirs(AUD_DIR, exist_ok=True)
    sids = sys.argv[1:] or ORDER_ALL
    E = Engine()
    for sid in sids:          # strictly serial
        render_scene(sid, E)


if __name__ == "__main__":
    main()
