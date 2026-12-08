"""Polish the approved ED master (四つの席_ED.mp4) without changing its design, text, length or audio.

Problem: the master's picture only updates every 2-5 frames (~8-12 fps, irregular), so motion judders.
Fix:     keep every genuinely new frame where it is, and rebuild the held frames in short gaps (<= MAX_GAP frames)
         by bidirectional optical-flow interpolation -> steady 30 fps motion.  Long holds (intentional still
         moments) stay still.  Then a clean lanczos upscale to 1920x1080 with light sharpening.
         Audio (the built-in closing voice) is copied bit-for-bit; frame count stays 669 (22.30 s).

python3 polish_ed.py MASTER_ED.mp4 OUT.mp4"""
import hashlib
import subprocess
import sys

import cv2
import numpy as np

ED_SHA = "31c88c888f3fdfa96696c712ca0c6f9f3b87e54773b1080b4bdb8ac3d7f963e4"
MAX_GAP = 6
FPS = 30


def probe_size(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout
    w, h = map(int, out.strip().split(","))
    return w, h


def read_frames(p, w, h):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def key_frames(p):
    """indices of frames that carry new picture content (ffmpeg mpdecimate)."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vf", "mpdecimate=hi=64*4:lo=64*2:frac=0.33,showinfo",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    ts = [float(s.split("pts_time:")[1].split()[0]) for s in log.splitlines() if "pts_time:" in s]
    return sorted({int(round(t * FPS)) for t in ts})


def interp(a, b, t, dis):
    ga, gb = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.cvtColor(b, cv2.COLOR_RGB2GRAY)
    f_ab = dis.calc(ga, gb, None)          # a -> b
    f_ba = dis.calc(gb, ga, None)          # b -> a
    h, w = ga.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    wa = cv2.remap(a, gx + t * f_ba[..., 0], gy + t * f_ba[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    wb = cv2.remap(b, gx + (1 - t) * f_ab[..., 0], gy + (1 - t) * f_ab[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return np.clip((1 - t) * wa.astype(np.float32) + t * wb.astype(np.float32) + 0.5, 0, 255).astype(np.uint8)


def main(src, out):
    sha = hashlib.sha256(open(src, "rb").read()).hexdigest()
    if sha.lower() != ED_SHA:
        raise SystemExit(f"ED master hash mismatch: {sha}")
    w, h = probe_size(src)
    fr = read_frames(src, w, h)
    n = len(fr)
    keys = key_frames(src)
    if keys[0] != 0:
        keys = [0] + keys
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    outf = fr.copy()
    rebuilt = 0
    for a, b in zip(keys, keys[1:]):
        g = b - a
        if 2 <= g <= MAX_GAP:
            for m in range(a + 1, b):
                outf[m] = interp(fr[a], fr[b], (m - a) / g, dis)
                rebuilt += 1
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                            "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a",
                            "-vf", "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0.0,format=yuv420p",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "animation", "-r", str(FPS),
                            "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    enc.stdin.write(outf.tobytes()); enc.stdin.close(); enc.wait()
    print(f"frames {n}, key frames {len(keys)}, rebuilt {rebuilt} held frames -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
