"""Polish the approved ED master (四つの席_ED.mp4) without changing its design, text, length or audio.

Problem: the master's picture only updates every 2-5 frames (~8-12 fps, irregular), so motion judders.
Fix:     keep every genuinely new frame where it is, and rebuild the held frames in short gaps (<= MAX_GAP frames)
         by bidirectional optical-flow interpolation -> steady 30 fps motion.  Long holds (intentional still
         moments) stay still.  Then a clean lanczos upscale to 1920x1080 with light sharpening.
         Audio (the built-in closing voice) is copied bit-for-bit; frame count stays 669 (22.30 s).

Sync fix (2026-12-09, user request: ripple sound, ripple animation and the subscribe click must land together):
  master timing: drop/ripple first visible 11.20 s, water-swoosh starts 11.31 s, click sound 12.88 s, button flips 13.43 s.
  -> one moment SYNC_T = 11.30 s (frame 339):
     * video: 3 hold frames inserted before the drop (impact now at frame 339); 3 frames removed from the only fully
       static run (orig frames 540-548, ~18 s) so the ED stays 669 frames
     * button: the master's own flip pop-in (orig frames 403-415) is composited onto frames 339-351, then the settled
       button is held until the master's own (now later) pop-in is over -> 「✓登録済み」 from 11.30 s
     * audio: the click (12.86-13.04 s) is lifted out, the gap refilled with the bed chord just before it, and the
       click laid at 11.30 s on top of the swoosh.  Voice untouched; audio written once more (wav sidecar for docking).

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


def key_frames(fr):
    """indices of frames that carry new picture content (mpdecimate-style: 8x8 block SAD, hi=4, lo=2, frac=0.33)."""
    g = fr.mean(3)
    h, w = g.shape[1] // 8 * 8, g.shape[2] // 8 * 8
    keys, last = [0], g[0]
    for i in range(1, len(g)):
        d = np.abs(g[i, :h, :w] - last[:h, :w]).reshape(h // 8, 8, w // 8, 8).mean((1, 3))
        if d.max() > 4 or (d > 2).mean() > 0.33:
            keys.append(i); last = g[i]
    return keys


SR = 24000
SYNC_F = 339                   # 11.30 s
DROP_F = 336                   # master frame where the drop first shows
ADD_AT, N_SHIFT = DROP_F, 3
REMOVE_AT = 542                # master frames 542..544 (inside the static run 540-548)
FLIP_SRC = range(403, 416)     # master's flip pop-in
SETTLED_REF = 480              # master frame with the settled 「✓登録済み」 button
PILL_BOX = (380, 450, 320, 595)
CLICK = (12.86, 13.04)         # master click sound
CLICK_ONSET = 12.875
BED = (12.725, 12.86)          # clean chord used to refill the old click spot
POLISH_VERSION = "sync3"


def pill_mask(fr):
    from scipy import ndimage
    y0, y1, x0, x1 = PILL_BOX
    g = fr[SETTLED_REF, y0:y1, x0:x1].mean(2) > 160
    lab, n = ndimage.label(g)
    sz = ndimage.sum(g, lab, range(1, n + 1))
    f = ndimage.binary_fill_holes(lab == (np.argmax(sz) + 1))
    f = ndimage.binary_dilation(f, iterations=3)
    m = np.zeros(fr.shape[1:3], np.float32)
    m[y0:y1, x0:x1] = f
    return cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]


def sync_video(fr):
    idx = list(range(len(fr)))
    idx = idx[:ADD_AT] + [ADD_AT - 1] * N_SHIFT + idx[ADD_AT:]
    k = idx.index(REMOVE_AT)
    idx = idx[:k] + idx[k + N_SHIFT:]
    out = fr[idx].copy()
    m = pill_mask(fr)
    flip = list(FLIP_SRC)
    settled_until = idx.index(flip[-1])            # new index where the master's own pop-in has finished
    for j in range(SYNC_F, settled_until + 1):
        k = j - SYNC_F
        src = fr[flip[k]] if k < len(flip) else fr[SETTLED_REF]
        out[j] = (m * src + (1 - m) * out[j]).astype(np.uint8)
    return out


def sync_audio(x):
    a, b = int(CLICK[0] * SR), int(CLICK[1] * SR)
    L = b - a
    click = x[a:b].copy()
    f = int(0.005 * SR)
    click[:f] *= np.linspace(0, 1, f); click[-f:] *= np.linspace(1, 0, f)
    xf = int(0.02 * SR)
    ramp = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
    src = x[int(BED[0] * SR):int(BED[1] * SR)]       # clean sustained chord just before the click (no voice, no tick)
    bed = src.copy()
    while len(bed) < L:                              # loop it with equal-power crossfades
        nxt = src.copy()
        bed[-xf:] = bed[-xf:] * (1 - ramp) + nxt[:xf] * ramp
        bed = np.concatenate([bed, nxt[xf:]])
    bed = bed[:L]
    y = x.copy()
    seg = bed.copy()
    seg[:xf] = x[a:a + xf] * (1 - ramp) + bed[:xf] * ramp
    seg[-xf:] = bed[-xf:] * (1 - ramp) + x[b - xf:b] * ramp
    y[a:b] = seg
    at = int((SYNC_F / FPS - (CLICK_ONSET - CLICK[0])) * SR)
    y[at:at + L] += click
    return y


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
    fr = sync_video(read_frames(src, w, h))
    n = len(fr)
    keys = sorted(set(key_frames(fr)) | {SYNC_F})
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    outf = fr.copy()
    rebuilt = 0
    for a, b in zip(keys, keys[1:]):
        g = b - a
        if 2 <= g <= MAX_GAP and b != SYNC_F:      # never blend into the sync frame: the press must be a clean cut
            for m in range(a + 1, b):
                outf[m] = interp(fr[a], fr[b], (m - a) / g, dis)
                rebuilt += 1
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    au = sync_audio(np.frombuffer(raw, np.float32).astype(np.float64))[: n * SR // FPS]
    wav = out.rsplit(".", 1)[0] + ".wav"
    import wave
    with wave.open(wav, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
        wv.writeframes((np.clip(au, -1, 1 - 1 / 32768) * 32767).round().astype(np.int16).tobytes())
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
                            "-vf", "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0.0,format=yuv420p",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "animation", "-r", str(FPS),
                            "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "1", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    enc.stdin.write(outf.tobytes()); enc.stdin.close(); enc.wait()
    print(f"frames {n}, key frames {len(keys)}, rebuilt {rebuilt} held frames -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
