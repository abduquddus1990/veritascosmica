"""Har bir shot uchun tayyor klip: rasm -> silliq Ken Burns (OpenCV, subpiksel), video -> qirqish/ramka/tezlik.

shot maydonlari:
  src, kind, credit           — fetch.py ga qarang
  dur                         — soniya (render.py hisoblaydi)
  move  (rasm): push | pull | push_fast | pan_left | pan_right | pan_up | pan_down | still   (standart: push)
  focus (rasm): [x, y] 0..1   — kamera qayerga yaqinlashadi (masalan qora tuynuk markazi)
  zoom  (rasm): [z0, z1]      — moveni qo'lda belgilash
  in    (video): manbadan boshlanish soniyasi
  speed (video): 0.5..2       — <1 sekin (kosmosda yaxshi ko'rinadi)
  frame: cover (to'liq to'ldirish, standart) | fit (xira fon + to'liq kadr — 16:9 kadr vertikal Shorts'da)
  cx    (video, cover): 0..1  — gorizontal markaz (9:16 qirqishda obyekt chetda bo'lsa)
"""
import subprocess
import cv2
import numpy as np
from common import ff, probe, FPS, PRESET

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-an"]


def _ease(x):
    return x * x * (3 - 2 * x)


MOVES = {  # (z0, z1, dx, dy) dx/dy — markaz siljishi (kadr ulushida)
    "push": (1.0, 1.14, 0, 0), "pull": (1.14, 1.0, 0, 0), "push_fast": (1.0, 1.45, 0, 0),
    "pan_left": (1.12, 1.12, 0.08, 0), "pan_right": (1.12, 1.12, -0.08, 0),
    "pan_up": (1.12, 1.12, 0, 0.08), "pan_down": (1.12, 1.12, 0, -0.08), "still": (1.02, 1.05, 0, 0),
}


def image_clip(path, out, W, H, dur, move="push", focus=(0.5, 0.5), zoom=None, frame="cover"):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError(f"Rasm o'qilmadi: {path}")
    z0, z1, dx, dy = MOVES.get(move, MOVES["push"])
    if zoom:
        z0, z1 = zoom
    zmax = max(z0, z1)
    ih, iw = img.shape[:2]
    if frame == "fit":
        fg_s = min(W / iw, H / ih)
        bg = cv2.resize(img, (max(1, int(iw * max(W / iw, H / ih))), max(1, int(ih * max(W / iw, H / ih)))))
        bg = bg[(bg.shape[0] - H) // 2:(bg.shape[0] - H) // 2 + H, (bg.shape[1] - W) // 2:(bg.shape[1] - W) // 2 + W]
        bg = cv2.GaussianBlur(cv2.resize(bg, (W // 4, H // 4)), (0, 0), 6)
        bg = (cv2.resize(bg, (W, H)) * 0.45).astype(np.uint8)
        fg = cv2.resize(img, (int(iw * fg_s), int(ih * fg_s)), interpolation=cv2.INTER_AREA)
        canvas = bg.copy()
        y0, x0 = (H - fg.shape[0]) // 2, (W - fg.shape[1]) // 2
        canvas[y0:y0 + fg.shape[0], x0:x0 + fg.shape[1]] = fg
        img, (ih, iw) = canvas, canvas.shape[:2]
    # manbani keraklidan ortiq kattalikda saqlamaymiz (tezlik)
    s_cover = max(W / iw, H / ih)
    need = s_cover * zmax * 1.25
    if need < 1:
        img = cv2.resize(img, (int(iw * need), int(ih * need)), interpolation=cv2.INTER_AREA)
        ih, iw = img.shape[:2]
        s_cover = max(W / iw, H / ih)
    n = max(1, round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", *ENC, str(out)], stdin=subprocess.PIPE)
    fx, fy = focus[0] * iw, focus[1] * ih
    for i in range(n):
        k = _ease(i / max(1, n - 1))
        s = s_cover * (z0 + (z1 - z0) * k)
        cx = fx + (k - 0.5) * dx * W / s
        cy = fy + (k - 0.5) * dy * H / s
        hw, hh = W / (2 * s), H / (2 * s)               # ko'rinadigan yarim o'lcham (manba pikselida)
        cx = min(max(cx, hw), iw - hw)
        cy = min(max(cy, hh), ih - hh)
        M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
        fr = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg (image_clip) xato")


def video_clip(path, out, W, H, dur, start=0.0, speed=1.0, frame="cover", cx=0.5):
    info = probe(path)
    avail = max(0.1, info["dur"] - start)
    speed = float(speed)
    if avail / speed < dur:                              # manba qisqa: avval sekinlashtiramiz (0.5x gacha)
        speed = max(0.5, avail / dur)
    pts = f"setpts=PTS/{speed:.4f}"
    if frame == "fit":
        vf = (f"[0:v]{pts},fps={FPS},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"scale={W//4}:{H//4},gblur=sigma=8,scale={W}:{H},eq=brightness=-0.18[bg];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
              f"tpad=stop_mode=clone:stop_duration={dur},setsar=1,format=yuv420p[v]")
    else:
        vf = (f"[0:v]{pts},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})/2,tpad=stop_mode=clone:stop_duration={dur},setsar=1,format=yuv420p[v]")
    ff("-ss", start, "-i", path, "-filter_complex", vf, "-map", "[v]", "-t", dur, *ENC, out)


def starfield(W, H, seed=7):
    """'card' shotlari uchun fon: chuqur qora-ko'k gradient + yulduzlar (o'zimizniki, litsenziyasiz)."""
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, H)[:, None]
    base = np.zeros((H, W, 3), np.float32)
    base[..., 0] = 18 + 22 * (1 - y)      # B
    base[..., 1] = 8 + 8 * (1 - y)        # G
    base[..., 2] = 6 + 10 * y             # R
    n = W * H // 900
    xs, ys = rng.integers(0, W, n), rng.integers(0, H, n)
    br = rng.power(6, n) * 255
    for x, yy, b in zip(xs, ys, br):
        cv2.circle(base, (int(x), int(yy)), 1 if b < 200 else 2, (b, b, b * 0.95), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(base, (0, 0), 3)
    return np.clip(base + glow * 0.6, 0, 255).astype(np.uint8)


def card_clip(out, W, H, dur, tmpdir, seed=7):
    bgp = tmpdir / f"stars_{W}x{H}_{seed}.png"
    if not bgp.exists():
        cv2.imwrite(str(bgp), starfield(W, H, seed))
    image_clip(bgp, out, W, H, dur, move="still")


def make_shot(shot, path, kind, out, W, H, tmpdir):
    dur = shot["dur"]
    if kind == "card":
        return card_clip(out, W, H, dur, tmpdir, shot.get("seed", 7))
    if kind == "video":
        return video_clip(path, out, W, H, dur, shot.get("in", 0), shot.get("speed", 1.0), shot.get("frame", "cover"), shot.get("cx", 0.5))
    return image_clip(path, out, W, H, dur, shot.get("move", "push"), tuple(shot.get("focus", (0.5, 0.5))),
                      shot.get("zoom"), shot.get("frame", "cover"))
