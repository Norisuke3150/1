"""Scene registry for episode 3."""
from engine import ChapterCard
from scenes_a import SCENES_A

SCENE_CLASSES = dict(SCENES_A)
for _sid in ("S04", "S07", "S10", "S13"):
    SCENE_CLASSES[_sid] = (lambda s: (lambda E: ChapterCard(E, s)))(_sid)
from scenes_d import SCENES_D
SCENE_CLASSES.update(SCENES_D)
from scenes_e import SCENES_E
SCENE_CLASSES.update(SCENES_E)
from scenes_b import SCENES_B
SCENE_CLASSES.update(SCENES_B)
from scenes_c import SCENES_C
SCENE_CLASSES.update(SCENES_C)
from scenes_f import SCENES_F
SCENE_CLASSES.update(SCENES_F)
