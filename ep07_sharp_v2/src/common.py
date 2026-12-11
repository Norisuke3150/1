"""sharp_v2 shared paths/constants (audio.py imports SCRIPT, FPS, ROOT, wav_path from here)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
W, H = 1920, 1080
SCRIPT_PATH = os.path.join(ROOT, "script.json")
SCRIPT = json.load(open(SCRIPT_PATH, encoding="utf-8"))
FONTS = os.path.join(ROOT, "assets", "fonts")


def wav_path(rel):
    return os.path.join(ROOT, rel)
