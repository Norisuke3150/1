"""イージングとトゥイーン補助."""
import math


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def progress(t, start, dur):
    """t が [start, start+dur] のどこにあるか 0..1."""
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return clamp((t - start) / dur)


def ease_out_cubic(p):
    return 1 - (1 - p) ** 3


def ease_in_out_cubic(p):
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def ease_out_expo(p):
    return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)


def ease_out_back(p, s=1.3):
    p -= 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


def lerp(a, b, p):
    return a + (b - a) * p


def lerp_color(c1, c2, p):
    return tuple(int(round(lerp(a, b, p))) for a, b in zip(c1, c2))


def fade(t, dur, fin=0.5, fout=0.0):
    """カット内のフェードイン/アウト係数."""
    a = 1.0
    if fin > 0:
        a = min(a, clamp(t / fin))
    if fout > 0:
        a = min(a, clamp((dur - t) / fout))
    return a


def pulse(t, period=1.6):
    return 0.5 + 0.5 * math.sin(2 * math.pi * t / period)
