"""Render the homepage "Recent Highlights" loop.

One bento grid, every clip visible at once: Pixel Code Policy (real tasks,
dexterous hands, drone) on the left, earlier physical-digital-twin work on the
right. Each tile crossfades its tail into its head, so the video loops
seamlessly.

    python3 tools/make_highlights.py            # writes files/research-highlights.mp4 + poster
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HOME = os.path.expanduser("~")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN = f"{HOME}/Downloads/pixel_code_policy/02_videos/pixel_code_policy_videos_processed_clean"
FILES = f"{ROOT}/files"
# Clips downloaded from project pages, kept outside the repo so they are not published.
EXTRA = os.path.join(os.path.dirname(ROOT), "highlight_sources")
FONT = f"{HOME}/drone_racing_pcp/videos/fonts/Inter-Variable.ttf"

W, H, FPS = 1920, 1080, 30
LOOP = 8.0            # seconds in the loop
XF = 0.6              # crossfade tail -> head
N_OUT = int(LOOP * FPS)
N_SRC = int((LOOP + XF) * FPS)

BG = (244, 240, 232)
INK = (23, 33, 38)
INK_SOFT = (82, 96, 102)
RADIUS = 18

# ---- grid: 3 x 3 equal tiles. Columns 0-1 Pixel Code Policy, column 2 earlier work.
M, HEADER, GAP, ZONE_GAP = 32, 58, 18, 44
COL = (W - 2 * M - GAP - ZONE_GAP) // 3
TOP = M + HEADER
ROW = (H - TOP - M - 2 * GAP) // 3
LEFT_X = M
RIGHT_X = M + 2 * COL + GAP + ZONE_GAP


def cell(col, row):
    x0 = LEFT_X + col * (COL + GAP) if col < 2 else RIGHT_X
    return x0, TOP + row * (ROW + GAP), COL, ROW


# Sim composites (cube, pen): footage card minus the "what the robot sees" inset.
SIM_HAND = "1000:528:240:362"

TILES = [
    # Pixel Code Policy: real world (column 0) ---------------------------------
    dict(src=f"{CLEAN}/task_demos/knot_tie.mp4", start=126.5, speed=6, fx=0.5, fy=0.5,
         label="Tying a knot", tag="6×", rect=cell(0, 0)),
    dict(src=f"{CLEAN}/task_demos/reveal_ball_normal.mp4", start=42, speed=3, fx=0.5, fy=0.5,
         label="Hidden ball", tag="3×", rect=cell(0, 1)),
    dict(src=f"{CLEAN}/task_demos/fold_three_clothes.mp4", start=34, speed=4, fx=0.5, fy=0.5,
         label="Folding clothes", tag="4×", rect=cell(0, 2)),
    # Pixel Code Policy: simulation (column 1) ---------------------------------
    dict(src=f"{CLEAN}/temp_demos/drone_racing_d_random_layouts_1x_v1.mp4", start=0, speed=1,
         crop="1100:619:680:180", fx=0.5, fy=0.5,
         label="Drone racing", tag="sim · 1×", rect=cell(1, 0)),
    dict(src=f"{CLEAN}/temp_demos/pcp_leap_rotate_v1.mp4", start=0, speed=1,
         crop=SIM_HAND, fx=0.4, fy=0.5,
         label="Cube rotation", tag="sim · 2×", rect=cell(1, 1)),
    dict(src=f"{CLEAN}/temp_demos/pcp_pen_spin_v2.mp4", start=3.2, speed=1,
         crop=SIM_HAND, fx=0.5, fy=0.5,
         label="Pen spinning", tag="sim · 1×", rect=cell(1, 2)),
    # Earlier work (column 2) --------------------------------------------------
    dict(src=f"{FILES}/phystwin-highlights.mp4", start=0, speed=1, crop="620:285:15:365",
         fx=0.5, fy=0.5, label="PhysTwin", tag="ICCV 2025", rect=cell(2, 0)),
    dict(src=f"{FILES}/boba-loop.mp4", start=2, speed=1, fx=0.5, fy=0.5,
         label="Boba", tag="ECCV 2026", rect=cell(2, 1)),
    # real2sim-eval.github.io/files/concat-toy.mp4: two 848x480 panels side by side;
    # keep the middle of each so both halves show the toy and the bin.
    dict(src=f"{EXTRA}/real2sim_concat-toy.mp4", start=0, speed=1,
         pre="split[a][b];[a]crop=470:480:160:0[l];[b]crop=470:480:1008:0[r];[l][r]hstack",
         fx=0.5, fy=0.5, label="Real-to-Sim Eval", tag="ICRA 2026", rect=cell(2, 2)),
]


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight] + ([] if len(f.get_variation_axes()) == 1 else [14]))
    except Exception:
        pass
    return f


F_HEAD = font(34, 650)
F_SUB = font(22, 450)
F_PILL = font(22, 600)


def load_tile(t):
    """Frames for one tile. With window=(a, b) the window is played forward then
    backward (ping-pong), stretched to fill the loop."""
    _, _, w, h = t["rect"]
    win = t.get("window")
    if win:
        n_half = N_SRC // 2 + 1
        speed = (win[1] - win[0]) * FPS / n_half
    else:
        speed = t["speed"]
    chain = [t["pre"]] if t.get("pre") else []
    if t.get("crop"):
        chain.append(f"crop={t['crop']}")
    chain.append(f"setpts=PTS/{speed}")
    chain.append(f"fps={FPS}")
    chain.append(f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos")
    chain.append(f"crop={w}:{h}:(iw-{w})*{t['fx']}:(ih-{h})*{t['fy']}")
    chain.append("format=rgb24")
    if win:
        inp = ["-ss", str(win[0]), "-t", str(win[1] - win[0]), "-i", t["src"]]
    else:
        loop = ["-ignore_loop", "0"] if t["src"].endswith(".gif") else ["-stream_loop", "-1"]
        inp = [*loop, "-ss", str(t["start"]), "-i", t["src"], "-frames:v", str(N_SRC)]
    cmd = ["ffmpeg", "-v", "error", *inp, "-vf", ",".join(chain), "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    if win:
        seq = np.concatenate([arr, arr[-2:0:-1]])
        arr = seq[np.arange(N_SRC) % len(seq)]
    if len(arr) < N_SRC:
        sys.exit(f"{t['label']}: only {len(arr)} frames")
    return arr


def rounded_mask(w, h, r, scale=4):
    m = Image.new("L", (w * scale, h * scale), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * scale - 1, h * scale - 1), r * scale, fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32)[..., None] / 255.0


def static_background():
    img = Image.new("RGB", (W, H), BG)
    # layered 3D shadow under every card: contact, key, ambient
    for blur, dy, alpha in ((3, 2, 0.20), (14, 12, 0.14), (42, 30, 0.10)):
        sh = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(sh)
        for t in TILES:
            x, y, w, h = t["rect"]
            d.rounded_rectangle((x, y + dy, x + w, y + h + dy), RADIUS, fill=int(255 * alpha))
        sh = sh.filter(ImageFilter.GaussianBlur(blur))
        img.paste(Image.new("RGB", (W, H), (20, 24, 28)), (0, 0), sh)
    d = ImageDraw.Draw(img)
    for x, title, sub in ((LEFT_X, "Pixel Code Policy", "visuomotor policies represented as code"),
                          (RIGHT_X, "Physical Digital Twins", "earlier work")):
        base = M + 40
        d.text((x + 2, base), title, font=F_HEAD, fill=INK, anchor="ls")
        tw = d.textlength(title, font=F_HEAD)
        d.text((x + 2 + tw + 16, base), sub, font=F_SUB, fill=INK_SOFT, anchor="ls")
    return np.asarray(img, np.float32)


def pill_layer():
    """One calm label per tile: white name, then speed or venue in softer white."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ph, pad, sep = 40, 16, 10
    for t in TILES:
        x, y, w, h = t["rect"]
        lw = d.textlength(t["label"], font=F_PILL)
        tag = t.get("tag")
        tw = d.textlength(tag, font=F_PILL) if tag else 0
        pw = pad + lw + (sep + tw if tag else 0) + pad
        if pw > w - 28:
            sys.exit(f"pill too wide for tile: {t['label']} ({pw:.0f} > {w - 28})")
        px, py = x + 14, y + h - 14 - ph
        d.rounded_rectangle((px, py, px + pw, py + ph), ph // 2, fill=(16, 22, 26, 175))
        d.text((px + pad, py + ph / 2), t["label"], font=F_PILL, fill=(255, 255, 255, 255), anchor="lm")
        if tag:
            d.text((px + pad + lw + sep, py + ph / 2), tag, font=F_PILL,
                   fill=(255, 255, 255, 165), anchor="lm")
    a = np.asarray(layer, np.float32)
    return a[..., :3], a[..., 3:] / 255.0


def main(out_mp4, out_poster):
    bg = static_background()
    pill_rgb, pill_a = pill_layer()
    clips = []
    for t in TILES:
        print("loading", t["label"], flush=True)
        clips.append((t, load_tile(t), rounded_mask(*t["rect"][2:], RADIUS)))

    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
         "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-tune", "film",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-color_range", "tv", "-movflags", "+faststart", "-an", out_mp4],
        stdin=subprocess.PIPE)
    nx = int(XF * FPS)
    for i in range(N_OUT):
        frame = bg.copy()
        for t, arr, mask in clips:
            x, y, w, h = t["rect"]
            # Output frame i shows source frame nx + i; over the last nx frames the
            # source head (0..nx-1) fades in, so frame N_OUT-1 -> 0 is continuous and
            # frame 0 itself is a clean, unblended frame (it is also the poster).
            f = arr[nx + i].astype(np.float32)
            k = i - (N_OUT - nx)
            if k >= 0:
                a = (k + 1) / nx
                f = (1 - a) * f + a * arr[k].astype(np.float32)
            region = frame[y:y + h, x:x + w]
            region[:] = mask * f + (1 - mask) * region
        frame = pill_a * pill_rgb + (1 - pill_a) * frame
        out = np.clip(frame + 0.5, 0, 255).astype(np.uint8)
        if i == 0:
            Image.fromarray(out).save(out_poster, quality=88)
        enc.stdin.write(out.tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", out_mp4)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else f"{FILES}/research-highlights.mp4"
    poster = out.rsplit(".", 1)[0] + "-poster.jpg"
    main(out, poster)
