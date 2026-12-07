"""CCTV-style degradation: low-res + blur + noise + JPEG + darker/lower-contrast. Used for training copies and for a robustness test."""
import numpy as np, io, random
from PIL import Image, ImageFilter
def degrade(im, rng):
    im = im.convert('RGB'); W, H = im.size
    s = rng.uniform(0.30, 0.65)                       # lose resolution (small distant screens)
    im = im.resize((max(32, int(W*s)), max(32, int(H*s))), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    if rng.random() < 0.6: im = im.filter(ImageFilter.GaussianBlur(rng.uniform(0.4, 1.3)))
    a = np.asarray(im).astype(np.float32)
    g = rng.uniform(0.55, 1.15)                       # gamma: darker rooms / night
    a = 255*np.power(a/255.0, 1/g) if g < 1 else a
    a = a*rng.uniform(0.6, 1.05) + rng.uniform(-8, 12)  # contrast / offset
    a = a + np.random.default_rng(rng.randint(0, 10**9)).normal(0, rng.uniform(2, 9), a.shape)
    if rng.random() < 0.5:                            # colour cast (CCTV white balance)
        a = a*np.array([rng.uniform(0.9,1.1), rng.uniform(0.9,1.1), rng.uniform(0.9,1.1)])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=rng.randint(22, 55)); buf.seek(0)
    return Image.open(buf).convert('RGB')
