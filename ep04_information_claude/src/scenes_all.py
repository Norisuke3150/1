"""Scene registry (episode order)."""
from base4 import Chapter4
from scenes4_a import S01, S02, S05, S06
import importlib

SCENE_CLASSES = {"S01": S01, "S02": S02, "S05": S05, "S06": S06}
for sid in ("S04", "S07", "S10", "S13"):
    SCENE_CLASSES[sid] = (lambda s: (lambda E: Chapter4(E, s)))(sid)
for mod in ("scenes4_b", "scenes4_c", "scenes4_d"):
    try:
        m = importlib.import_module(mod)
        SCENE_CLASSES.update(m.SCENES)
    except ModuleNotFoundError as e:
        if e.name != mod:
            raise
