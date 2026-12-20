"""Umumiy yordamchilar: yo'llar, ffmpeg, ffprobe."""
import json, subprocess, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FONTS = REPO / "engine" / "fonts"
TZ = datetime.timezone(datetime.timedelta(hours=5))  # Toshkent


def today():
    return datetime.datetime.now(TZ).date()


def ff(*args, quiet=True):
    cmd = ["ffmpeg", "-y", "-hide_banner"] + (["-loglevel", "error"] if quiet else []) + [str(a) for a in args]
    subprocess.run(cmd, check=True)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"dur": float(d["format"].get("duration", 0) or 0), "w": v.get("width"), "h": v.get("height")}

# Tashqi tekstura/kutubxona krediti (CC BY 4.0 talabi) — har YouTube tavsifiga qo'shiladi
TEXTURE_CREDIT = ("Textures: Solar System Scope (CC BY 4.0, solarsystemscope.com/textures); "
                  "Earth imagery: NASA Visible Earth. 3D engine: three.js (MIT).")
