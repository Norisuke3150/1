"""Programme timeline (frame-exact). Durations follow the design table; OP/ED are 240 / 669 frames."""
FPS = 30
ORDER = ["S01", "S02", "OP", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17", "ED"]
DUR = {"S01": 74.24, "S02": 63.74, "OP": 8.00, "S04": 2.5, "S05": 58.68, "S06": 159.07, "S07": 2.5, "S08": 73.86, "S09": 167.52,
       "S10": 2.5, "S11": 74.49, "S12": 126.70, "S13": 2.5, "S14": 71.04, "S15": 123.68, "S16": 117.27, "S17": 43.22, "ED": 22.30}
FIXED = {"OP": 240, "ED": 669}


def frames():
    out, t, f0 = {}, 0.0, 0
    for sid in ORDER:
        t += DUR[sid]
        f1 = f0 + FIXED[sid] if sid in FIXED else int(round(t * FPS))
        out[sid] = (f0, f1 - f0)
        f0 = f1
    return out


if __name__ == "__main__":
    for sid, (a, n) in frames().items():
        print(f"{sid:4s} start {a / FPS:8.3f}s  ({a // FPS // 60:02d}:{a / FPS % 60:05.2f})  frames {n}")
    a, n = frames()["ED"]
    print("total", (a + n) / FPS)
