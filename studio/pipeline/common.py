"""Umumiy yordamchilar: yo'llar, ffmpeg, epizod yuklash, format o'lchamlari."""
import json, os, subprocess, datetime
from pathlib import Path

STUDIO = Path(__file__).resolve().parent.parent
REPO = STUDIO.parent
EPISODES = STUDIO / "episodes"
CACHE = Path(os.environ.get("STUDIO_CACHE", REPO / ".cache" / "studio"))
BUILD = Path(os.environ.get("STUDIO_BUILD", REPO / "build"))
FONTS = STUDIO / "fonts"
STATE = STUDIO / "state"
TZ = datetime.timezone(datetime.timedelta(hours=5))          # Toshkent
PRESET = os.environ.get("X264_PRESET", "veryfast")           # Actions'da "medium"
FPS = 30

SIZES = {  # (format, resolution) -> (W, H)
    ("short", "1080p"): (1080, 1920),
    ("short", "4k"): (2160, 3840),
    ("long", "1080p"): (1920, 1080),
    ("long", "4k"): (3840, 2160),
}


def today():
    return datetime.datetime.now(TZ).date().isoformat()


def ff(*args, quiet=True):
    cmd = ["ffmpeg", "-y", "-hide_banner"] + (["-loglevel", "error"] if quiet else []) + [str(a) for a in args]
    subprocess.run(cmd, check=True)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"dur": float(d["format"].get("duration", 0) or 0), "w": v.get("width"), "h": v.get("height")}


def load_episode(slug_or_path):
    p = Path(slug_or_path)
    if p.is_dir():
        p = p / "episode.json"
    elif not p.exists():
        p = EPISODES / slug_or_path / "episode.json"
    ep = json.loads(p.read_text(encoding="utf-8"))
    ep.setdefault("slug", p.parent.name)
    ep.setdefault("format", "short")
    ep.setdefault("resolution", "1080p")
    ep["_dir"] = p.parent
    return ep


def size_of(ep):
    return SIZES[(ep["format"], ep["resolution"])]


def all_episodes():
    for p in sorted(EPISODES.glob("*/episode.json")):
        yield load_episode(p)


def read_state():
    f = STATE / "sent.json"
    return json.loads(f.read_text()) if f.exists() else {}


def write_state(st):
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / "sent.json").write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")
