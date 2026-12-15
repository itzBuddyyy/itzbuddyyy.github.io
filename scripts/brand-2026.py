# Web-size copies of the approved 2026 logo kit (originals unchanged: only crops and Lanczos resampling).
# Kit: 06 Output/Brand/itzBuddy/logo-kit-2026-12. Run from the project root: python scripts/brand-2026.py
import pathlib, shutil
from PIL import Image

KIT = pathlib.Path(__file__).resolve().parents[3] / "06 Output/Brand/itzBuddy/logo-kit-2026-12"
OUT = pathlib.Path("assets/brand/2026"); OUT.mkdir(parents=True, exist_ok=True)
LZ = Image.LANCZOS

def square(layer, size, pad):
    """B03 diamond centred in a square: object box + pad (as a share of the box) around it."""
    im = Image.open(KIT / f"01-masters/B03-logo-{layer}.png")
    x0, y0, x1, y1 = Image.open(KIT / "01-masters/B03-logo-object.png").getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox()
    s = max(x1 - x0, y1 - y0) * (1 + 2 * pad); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box = tuple(round(v) for v in (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2))
    return im.crop(box).resize((size, size), LZ)

def height(img, h):
    return img.resize((round(img.width * h / img.height), h), LZ)

# diamond: object only for small UI (no glow halo), object + glow where it sits on the dark page
square("object", 72, 0.04).save(OUT / "logo-diamond-72.png")          # nav on phones, 36 css px @2x
square("full", 168, 0.12).save(OUT / "logo-diamond-glow-168.png")      # intro 84 px, hero up to 76 px, @2x
square("full", 600, 0.12).save(OUT / "logo-diamond-glow-600.png")      # stream overlays (stinger 300 px)
square("full", 240, 0.12).save("overlays/logo-diamond-glow-240.png")   # starting-soon scene, 120 px @2x
# header lock-up: diamond + script, 48 px tall @1x and @2x
lock = Image.open(KIT / "02-lockups/transparent/logo-text-h.png")
for s in (1, 2): height(lock, 48 * s).save(OUT / f"lockup-diamond-script-48@{s}x.png")
# script: the vector copy for the page, a raster for the overlay name plate
shutil.copyfile(KIT / "01-masters/A01-trace.svg", OUT / "itzbuddy-script.svg")
height(Image.open(KIT / "01-masters/A01-trace-4096.png"), 240).save(OUT / "itzbuddy-script-240h.png")
# icons: the diamond
shutil.copyfile(KIT / "03-uses/favicon/favicon.ico", OUT / "favicon.ico")
shutil.copyfile(KIT / "03-uses/favicon/favicon-32.png", OUT / "favicon-32.png")
shutil.copyfile(KIT / "03-uses/favicon/apple-touch-icon-180.png", OUT / "apple-touch-icon-180.png")
# og card 1200x630: mascot + logo + text on true black
og = Image.new("RGB", (1200, 630), (0, 0, 0)); lk = Image.open(KIT / "02-lockups/transparent/mascot-logo-text-h.png")
lk.thumbnail((1040, 430), LZ); og.paste(lk, ((1200 - lk.width) // 2, (630 - lk.height) // 2), lk)
og.save(OUT / "og-1200x630.jpg", quality=90)

ico = Image.open(OUT / "favicon.ico"); assert {(16, 16), (32, 32)} <= set(ico.info.get("sizes", ico.ico.sizes())), "favicon.ico needs 16 and 32"
for f in sorted(OUT.iterdir()): print(f, f.stat().st_size)
