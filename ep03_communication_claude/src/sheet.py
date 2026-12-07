import sys
from PIL import Image
out = sys.argv[1]; files = sys.argv[2:]
cols = 2; w, h = 960, 540
rows = (len(files) + cols - 1) // cols
S = Image.new("RGB", (w * cols, h * rows), (0, 0, 0))
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS)
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out)
