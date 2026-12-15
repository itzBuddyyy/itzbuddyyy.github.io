# Builds the OBS assets in overlays/: camera frame PNG and the stinger transition (WebM with alpha).
# Run from the project root: python scripts/make-overlays.py   (needs Pillow + ffmpeg)
import math, os, shutil, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
VIOLET, DEEP, INK, WHITE = (124, 77, 255), (42, 17, 69), (7, 3, 12), (255, 255, 255)
OUT = "overlays/"
os.makedirs(OUT, exist_ok=True)
emblem = Image.open("assets/brand/2026/logo-diamond-glow-600.png")   # 2026 kit: B03 diamond (scripts/brand-2026.py)
wordmark = Image.open("assets/brand/2026/itzbuddy-script-240h.png")  # 2026 kit: A01 script

def fit(img, h):
    return img.resize((round(img.width * h / img.height), h), Image.LANCZOS)

# ---------- camera frame: transparent centre, thin white rim, violet corner (the emblem's accent), name plate
def camera_frame():
    S = 2  # supersample for smooth corners
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m, r, w = 28 * S, 36 * S, 6 * S
    d.rounded_rectangle((m, m, W * S - m, H * S - m), r, outline=WHITE + (235,), width=w)
    # violet accent on the top-right corner arc
    d.arc((W * S - m - 2 * r, m, W * S - m, m + 2 * r), 270, 360, fill=VIOLET + (255,), width=w)
    d.line((W * S - m - r - 120 * S, m + w // 2, W * S - m - r, m + w // 2), fill=VIOLET + (255,), width=w)
    d.line((W * S - m - w // 2, m + r, W * S - m - w // 2, m + r + 120 * S), fill=VIOLET + (255,), width=w)
    im = im.resize((W, H), Image.LANCZOS)
    # name plate, bottom-left: dark glass pill with emblem + wordmark
    ph, px, py = 92, 64, H - 64 - 92
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    e, wm = fit(emblem, 56), fit(wordmark, 60)
    pw = 28 + e.width + 22 + wm.width + 34
    pd.rounded_rectangle((px, py, px + pw, py + ph), ph // 2, fill=INK + (200,), outline=WHITE + (40,), width=2)
    plate.alpha_composite(e, (px + 28, py + (ph - e.height) // 2))
    plate.alpha_composite(wm, (px + 28 + e.width + 22, py + (ph - wm.height) // 2 + 2))
    im.alpha_composite(plate)
    im.save(OUT + "camera-frame.png")

# ---------- stinger: three bands sweep across, emblem pops in the middle, bands exit. Cut point = 0.5 s.
def ease(t):  # easeInOutCubic
    t = min(max(t, 0), 1)
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2

def stinger(fps=60, dur=1.3):
    tmp = tempfile.mkdtemp()
    skew = 420
    bands = [(DEEP, 0.00), (VIOLET, 0.06), (INK, 0.12)]  # colour, delay
    for i in range(round(fps * dur)):
        t = i / fps
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for col, dl in bands:
            a = ease((t - dl) / .42)          # enter: right edge travels from 0 to past the screen
            b = ease((t - .7 - dl) / .45)     # exit: left edge follows it out
            right = -skew + a * (W + 2 * skew)
            left = -skew + b * (W + 2 * skew) - skew
            if right > left:
                d.polygon([(left, H), (left + skew, 0), (right + skew, 0), (right, H)], fill=col + (255,))
        # emblem visible while the screen is covered (0.38 s – 0.95 s)
        k = min(ease((t - .38) / .18), 1 - ease((t - .8) / .15))
        if k > 0:
            e = fit(emblem, max(1, round(300 * (.85 + .15 * k))))
            e.putalpha(e.getchannel("A").point(lambda v: int(v * k)))
            im.alpha_composite(e, ((W - e.width) // 2, (H - e.height) // 2))
        im.save(f"{tmp}/f{i:04d}.png")
    assert Image.open(f"{tmp}/f{round(fps * .5):04d}.png").getchannel("A").getextrema()[0] == 255, "screen must be fully covered at the cut point"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", f"{tmp}/f%04d.png",
                    "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "6M", "-auto-alt-ref", "0", OUT + "stinger.webm"], check=True)
    # opaque preview so it can be watched in any player
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x3a3a3a:s={W}x{H}:r={fps}:d={dur}",
                    "-c:v", "libvpx-vp9", "-i", OUT + "stinger.webm", "-filter_complex", "[0][1]overlay=shortest=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", OUT + "stinger-preview.mp4"], check=True)
    shutil.rmtree(tmp)

camera_frame()
stinger()
print("ok")
