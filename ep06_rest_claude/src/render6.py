"""ep06 video render: python render6.py [n_workers]  -> build/chunks/{part}_{k:03d}.mp4 (video only)."""
import os, sys, subprocess, time, json
from multiprocessing import Pool
from common import ROOT, FPS, W, H, RS
CH = os.path.join(ROOT, "build", "chunks" if RS == 1 else f"chunks_rs{RS:g}")
CHUNK = 900   # frames


def job(args):
    part, k, f0, f1 = args
    out = os.path.join(CH, f"{part}_{k:03d}.mp4")
    if os.path.exists(out) and os.path.exists(out + ".ok"):
        return out, 0.0
    from scenes6 import Engine, Part
    P = Part(Engine(), part)
    w, h = int(W * RS), int(H * RS)
    t0 = time.time()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "20"), "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        s = P.render(f / FPS); s.flush()
        enc.stdin.write(bytes(s.get_data()))
    enc.stdin.close(); enc.wait()
    open(out + ".ok", "w").write(str(f1 - f0))
    return out, time.time() - t0


def plan():
    P = json.load(open(os.path.join(ROOT, "build", "plan.json")))
    jobs = []
    for part in ("pre", "main"):
        n = round(P[part]["dur"] * FPS)
        for k, f0 in enumerate(range(0, n, CHUNK)):
            jobs.append((part, k, f0, min(n, f0 + CHUNK)))
    return jobs


if __name__ == "__main__":
    os.makedirs(CH, exist_ok=True)
    jobs = plan()
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    t0 = time.time(); done = 0
    with Pool(nw) as pool:
        for out, dt in pool.imap_unordered(job, jobs):
            done += 1
            print(f"[{done}/{len(jobs)}] {os.path.basename(out)} {dt:.0f}s  elapsed {time.time()-t0:.0f}s", flush=True)
    print("ALL DONE", flush=True)
