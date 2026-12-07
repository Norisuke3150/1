from scenes_intro import SCENE_CLASSES as A
SCENE_CLASSES = {}
SCENE_CLASSES.update(A)
try:
    from scenes_ch1 import SCENE_CLASSES as B; SCENE_CLASSES.update(B)
except ImportError as e:
    if "scenes_ch1" not in str(e): raise
try:
    from scenes_ch2 import SCENE_CLASSES as C; SCENE_CLASSES.update(C)
except ImportError as e:
    if "scenes_ch2" not in str(e): raise
try:
    from scenes_ch3 import SCENE_CLASSES as D; SCENE_CLASSES.update(D)
except ImportError as e:
    if "scenes_ch3" not in str(e): raise
