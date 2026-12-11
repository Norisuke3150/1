"""Compositor + chunked render.  python3 render.py            -> build/chunks/{pre,main}_NNN.mp4
                                  python3 render.py --still 12.0 main 300.5 ...  -> build/stills/*.png (part-relative seconds)"""
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

import viz
from common import FPS, ROOT, W, H, SCRIPT
from specs import S
from tl import TL
from viz import BG1, BG2, GOLD, MUTED, MUTED2, TEXT, F, T, chip, rr, mix

CH = os.path.join(ROOT, "build", "chunks")
CHUNK = 900
END_FADE = 2.2
XFADE = 0.25
TITLE = SCRIPT["meta"]["title"]


def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip((x / W) * 0.45 + (y / H) * 0.55, 0, 1)[..., None]
    img = np.array(BG1, np.float32) * (1 - k) + np.array(BG2, np.float32) * k
    r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.45) / H) ** 2)[..., None]
    img *= 1 - 0.35 * np.clip(r - 0.25, 0, 1)
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for gx in range(80, W, 160):
        d.line((gx, 100, gx, H), fill=(255, 255, 255, 5))
    return Image.alpha_composite(im, ov)


BG = make_bg()
_cache = {}


def header(section):
    if ("hdr", section) in _cache:
        return _cache[("hdr", section)]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    beat, _, name = section.partition("｜")
    x = 60 + chip(d, (60, 52), beat.replace("Beat", "BEAT"), BG1, bg=GOLD, size=26)
    T(d, (x + 22, 52), name, 30, fill=TEXT, anchor="lm", w=700)
    T(d, (W - 60, 52), "シャープ「堺」3,800億円の決断", 26, fill=MUTED2, anchor="rm")
    d.line((60, 96, W - 60, 96), fill=(255, 255, 255, 28), width=2)
    _cache[("hdr", section)] = im
    return im


def subtitle(cue, k):
    key = ("sub", cue["i"], k)
    if key in _cache:
        return _cache[key]
    lines = cue["cards"][k][2]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bw = 1560
    bh = 176 if len(lines) == 2 else 112
    x0, y1 = (W - bw) / 2, 1040
    y0 = y1 - bh
    rr(d, (x0, y0, x0 + bw, y1), fill=(27, 38, 56, 217), r=18)
    cy = (y0 + y1) / 2
    if cue["speaker"] == "host":
        rr(d, (x0 + 28, cy - 30, x0 + 178, cy + 30), fill=TEXT, r=10)
        d.rectangle((x0 + 28, cy - 30, x0 + 40, cy + 30), fill=GOLD)
        T(d, (x0 + 109, cy), "解説", 32, fill=BG1, w=900)
    else:
        rr(d, (x0 + 28, cy - 30, x0 + 178, cy + 30), outline=GOLD, width=3, r=10)
        T(d, (x0 + 103, cy), "聞き手", 32, fill=GOLD, w=900)
    tx = x0 + 210 + (bw - 250) / 2
    size = min(viz.fit(l, 54, bw - 270, 700) for l in lines)
    lh = 72
    for j, l in enumerate(lines):
        T(d, (tx, cy + (j - (len(lines) - 1) / 2) * lh), l, size, fill=TEXT)
    _cache[key] = (im, y0)
    return _cache[key]


def annotation(text, top):
    key = ("ann", text, top)
    if key not in _cache:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        T(d, (W - 200, top - 34), "※ " + text, 28, fill=(203, 213, 225), anchor="rm")
        _cache[key] = im
    return _cache[key]


def vis_state(part, t):
    """Current visual event, its st dict, and the previous event (for the cross-fade)."""
    evs = TL["vis"][part]
    j = max([i for i, e in enumerate(evs) if e["t"] <= t + 1e-9] or [0])
    ev = evs[j]
    return j, ev, make_st(ev, t)


def make_st(ev, t):
    cue = TL["cues"][ev["cue"]]
    steps = sorted(int(s["sync"].rsplit("_", 1)[1]) for s in cue["steps"]) if ev["v"]["timing"] == "cue_start" else []
    st = dict(t=max(0.0, t - ev["t"]), steps=bool(steps), ph=99, pt=max(0.0, t - ev["t"]))
    if steps:
        cards = cue["cards"]
        idx = 1
        for k, (a, b, _) in enumerate(cards):
            if t >= a:
                idx = k + 1
        ph = sum(1 for n in steps if n <= idx)
        st["ph"] = ph
        start = ev["t"] if ph == 0 else cards[steps[ph - 1] - 1][0]
        st["pt"] = max(0.0, t - start)
    return st


def static(spec, st):
    if spec.get("blink") or spec["k"] == "quote" and st["t"] < 6 or spec.get("states") and "shake" in spec["states"] and st["t"] < 1.3:
        return False
    if st["t"] < 2.6:
        return False
    if st["steps"] and st["pt"] < 1.2:
        return False
    return True


def vlayer(ev, st):
    vid = ev["v"]["id"]
    spec = S[vid]
    if static(spec, st):
        key = ("vis", vid, st["ph"])
        if key not in _cache:
            _cache[key] = viz.draw_visual(spec, dict(st, t=99, pt=99))
        return _cache[key], True
    return viz.draw_visual(spec, st), False


def frame(part, f):
    t = f / FPS
    j, ev, st = vis_state(part, t)
    lay, stat = vlayer(ev, st)
    if j > 0 and st["t"] < XFADE:
        pev = TL["vis"][part][j - 1]
        pl, _ = vlayer(pev, make_st(pev, ev["t"] - 1e-3))
        k = viz.ease(st["t"] / XFADE)
        a = np.asarray(lay).astype(np.float32); b = np.asarray(pl).astype(np.float32)
        a[..., 3] *= k; b[..., 3] *= 1 - k
        out = np.maximum(a, 0)
        # premultiplied blend
        ca = a[..., :3] * a[..., 3:4] / 255; cb = b[..., :3] * b[..., 3:4] / 255
        al = a[..., 3:4] + b[..., 3:4] * (1 - a[..., 3:4] / 255)
        col = (ca + cb * (1 - a[..., 3:4] / 255)) / np.maximum(al / 255, 1e-6)
        lay = Image.fromarray(np.concatenate([col, al], -1).clip(0, 255).astype(np.uint8), "RGBA")
        stat = False
    # subtitles
    cue_sub = None
    for c in TL["cues"]:
        if c["part"] == part and c["start"] <= t < c["sub_end"]:
            for k, (a, b, _) in enumerate(c["cards"]):
                if a <= t < b or (k == len(c["cards"]) - 1 and t >= a):
                    cue_sub = (c, k)
            break
    sec = TL["cues"][ev["cue"]]["section"]
    ann = ev["v"].get("annotation", {}).get("text")
    key = ("frame", part, sec, ev["v"]["id"], st["ph"], cue_sub and (cue_sub[0]["i"], cue_sub[1]))
    total = TL["parts"][part][1]
    endk = 0.0
    if part == "main" and t > total - END_FADE:
        endk = viz.ease((t - (total - END_FADE)) / END_FADE)
    if stat and endk == 0 and key in _cache:
        rgb = _cache[key]
    else:
        im = Image.alpha_composite(BG, header(sec))
        im = Image.alpha_composite(im, lay)
        top = 1040 - 176
        if cue_sub:
            sl, top = subtitle(*cue_sub)
            im = Image.alpha_composite(im, sl)
        if ann:
            im = Image.alpha_composite(im, annotation(ann, top))
        rgb = np.asarray(im.convert("RGB")).copy()
        if endk > 0:
            rgb = (rgb.astype(np.float32) * (1 - endk)).astype(np.uint8)
        if stat and endk == 0:
            if len([k for k in _cache if k[0] == "frame"]) > 40:
                for k in [k for k in _cache if k[0] == "frame"][:20]:
                    del _cache[k]
            _cache[key] = rgb
    # progress bar over the whole programme (content time)
    pre_len = TL["parts"]["pre"][1]
    g = (t + (pre_len if part == "main" else 0)) / (pre_len + TL["parts"]["main"][1])
    out = rgb.copy()
    out[97:100, 60:60 + int((W - 120) * g)] = (np.array(GOLD) * (1 - endk)).astype(np.uint8)
    return out


def nframes(part):
    return int(round(TL["parts"][part][1] * FPS))


def render_chunk(args):
    part, ci = args
    n = nframes(part)
    a, b = ci * CHUNK, min(n, (ci + 1) * CHUNK)
    out = os.path.join(CH, f"{part}_{ci:03d}.mp4")
    if os.path.exists(out) and not os.environ.get("FORCE"):
        return out
    tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", os.environ.get("PRESET", "medium"), "-crf", os.environ.get("CRF", "18"),
                          "-pix_fmt", "yuv420p", "-threads", "2", "-g", "60", tmp], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(frame(part, f).tobytes())
    p.stdin.close(); p.wait()
    os.replace(tmp, out)
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--still":
        od = os.path.join(ROOT, "build", "stills"); os.makedirs(od, exist_ok=True)
        args = sys.argv[2:]
        for part, ts in zip(args[0::2], args[1::2]):
            f = int(float(ts) * FPS)
            Image.fromarray(frame(part, f)).save(os.path.join(od, f"{part}_{float(ts):07.2f}.png"))
        return
    os.makedirs(CH, exist_ok=True)
    jobs = [(p, i) for p in ("pre", "main") for i in range((nframes(p) + CHUNK - 1) // CHUNK)]
    with Pool(int(os.environ.get("JOBS", "4"))) as pool:
        for o in pool.imap_unordered(render_chunk, jobs):
            print("done", os.path.basename(o), flush=True)


if __name__ == "__main__":
    main()
