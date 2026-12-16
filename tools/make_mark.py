"""Cut the mushroom symbol (no lettering) out of the Google Sites logo, with a transparent background.
Writes assets/mark.png (header/footer icon) plus favicon, apple-touch and 192/512 icons."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = np.asarray(Image.open(os.path.join(ROOT, "source/logo/img2.png")).convert("RGB")).astype(float)
H, W, _ = im.shape
mx, mn = im.max(2), im.min(2)
# background = light and nearly grey (the cream gradient); symbol = brown/green ink
bgish = (mn > 200) & (mx - mn < 22)
lab, n = ndimage.label(bgish)
edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
bg = np.isin(lab, list(edge))
# soft alpha from distance to the cream colour, only on background-connected pixels' borders
cream = np.array([244, 242, 234.])
d = np.sqrt(((im - cream) ** 2).sum(2))
alpha = np.clip((d - 14) / 40, 0, 1)
alpha[~bg] = 1.0
alpha[bg & (d < 14)] = 0
# drop the lettering: everything right of the stem/helix below the vine tips
alpha[int(H * 0.47):, 252:] = 0
alpha[:, 340:] = 0
alpha[alpha < 0.12] = 0
a8 = (alpha * 255).astype(np.uint8)
rgba = np.dstack([im.astype(np.uint8), a8])
ys, xs = np.where(a8 > 20)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
sym = Image.fromarray(rgba, "RGBA").crop((x0, y0, x1, y1))
print("symbol box", (x0, y0, x1, y1), sym.size)
def square(img, pad=0.06):
    s = int(max(img.size) * (1 + 2 * pad))
    c = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c.paste(img, ((s - img.width) // 2, (s - img.height) // 2), img)
    return c
sq = square(sym)
out = lambda p: os.path.join(ROOT, "assets", p)
sq.resize((256, 256), Image.LANCZOS).save(out("mark.png"), optimize=True)
sq.resize((192, 192), Image.LANCZOS).save(out("logo-192.png"), optimize=True)
sq.resize((512, 512), Image.LANCZOS).save(out("logo-512.png"), optimize=True)
sq.resize((64, 64), Image.LANCZOS).save(out("favicon-64.png"), optimize=True)
sq.save(out("favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
# apple touch icon needs an opaque background
at = Image.new("RGBA", (180, 180), (255, 255, 255, 255))
at.alpha_composite(square(sym, 0.1).resize((180, 180), Image.LANCZOS))
at.convert("RGB").save(out("apple-touch-icon.png"), optimize=True)
