"""Programme clock -> which drawing. frame(ctx, t) draws one 1920x1080 frame."""
import bisect
from common5 import OP_DUR, part_span, PARTS
import parts_a
_PARTS = {}


def _load():
    if _PARTS:
        return
    import parts_a as A
    mods = [A]
    for name in ("parts_b", "parts_c", "parts_d", "parts_e"):
        try:
            mods.append(__import__(name))
        except ImportError:
            pass
    for m in mods:
        for v in vars(m).values():
            if isinstance(v, type) and getattr(v, "pid", "") and v.__module__ == m.__name__:
                _PARTS[v.pid] = v()
    # boundary crossfades where the part does not already dissolve on its own
    for a, b in (("p03", "p04"), ("p06", "p07"), ("p07", "p08"), ("p08", "p09"), ("p09", "p10_a"), ("p10_a", "p10_b"),
                 ("p10_b", "p10_c")):
        if a in _PARTS and b in _PARTS:
            _PARTS[b].prev = _PARTS[a]
            _PARTS[a].dip_out = True


def part_at(t):
    _load()
    for pid in PARTS:
        a, b = part_span(pid)
        if a <= t < b:
            return _PARTS.get(pid)
    return _PARTS.get(PARTS[-1])


def frame(ctx, t):
    if t < OP_DUR:
        parts_a.op_frame(ctx, t)
        return
    p = part_at(t)
    if p is None:
        ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.paint(); return
    p.frame(ctx, t)
