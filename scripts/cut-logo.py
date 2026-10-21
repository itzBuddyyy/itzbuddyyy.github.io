# Turns the Higgsfield logo masters (white + violet on black) into transparent PNGs and icons.
# Run from the project root: python scripts/cut-logo.py
import numpy as np
from PIL import Image

G, B = "assets/gen/", "assets/brand/"
BG = (7, 3, 12, 255)  # site --bg

def keyed(path, pad=0.04):
    """Luma-keyed alpha (black -> transparent), unpremultiplied so violet stays violet, cropped to ink."""
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    a = np.clip((rgb.max(axis=2) - 24) / (230 - 24), 0, 1)
    col = np.clip(rgb / np.maximum(a[..., None], 1e-3), 0, 255) * (a[..., None] > 0)
    img = Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8))
    ys, xs = np.where(a > 0.5)
    p = int(max(img.size) * pad)
    return img.crop((xs.min() - p, ys.min() - p, xs.max() + p + 1, ys.max() + p + 1))

def square(img, size, bg=(0, 0, 0, 0), scale=.68):
    canvas = Image.new("RGBA", (size, size), bg)
    im = img.copy(); im.thumbnail((int(size * scale),) * 2, Image.LANCZOS)
    canvas.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return canvas

emblem = keyed(G + "emblem-4k.png")
emblem.save(B + "emblem.png")
wordmark = keyed(G + "wordmark-inter-4k.png")
wordmark.save(B + "wordmark.png")

# horizontal lockup: emblem | thin divider | wordmark, emblem as tall as the wordmark block
h = wordmark.height
e = emblem.resize((round(emblem.width * h / emblem.height), h), Image.LANCZOS)
gap = h // 4
lock = Image.new("RGBA", (e.width + 2 * gap + 4 + wordmark.width, h), (0, 0, 0, 0))
lock.alpha_composite(e, (0, 0))
lock.paste((255, 255, 255, 110), (e.width + gap, h // 8, e.width + gap + 4, h - h // 8))
lock.alpha_composite(wordmark, (e.width + 2 * gap + 4, 0))
lock.save(B + "lockup-transparent.png")
on_black = Image.new("RGBA", (lock.width + 2 * h, lock.height + 2 * h), (0, 0, 0, 255))
on_black.alpha_composite(lock, (h, h))
on_black.convert("RGB").save(B + "lockup.png")
square(emblem, 1024, BG).save(B + "icon-1024.png")  # Twitch / Instagram / YouTube avatar
square(emblem, 180, BG).save(B + "apple-touch-icon.png")
square(emblem, 64, scale=.92).save(B + "favicon.png")

assert emblem.getpixel((0, 0))[3] == 0, "background should be transparent"
print("ok", emblem.size)
