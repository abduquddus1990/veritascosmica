"""Telegram Bot API yordamchilari — @YoutubeZanjirBot orqali admin chatiga yuborish (sen qo'lda YouTube'ga yuklaysan).

ENV: TG_BOT_TOKEN, TG_ADMIN_CHAT_ID  (GitHub Secrets)
Bot API cheklovi: sendVideo ≤ 50 MB.
  Shorts  — kerak bo'lsa bitreyt bilan siqiladi (vertikal 1080p 40 s ~ 15–30 MB, odatda siqish shart emas).
  Uzun    — to'liq sifatli fayl GitHub Release'ga yuklanadi, botga: havola + 720p ko'rinish + meta.md.
"""
import os, subprocess, json, time
from pathlib import Path
import requests
from util import ff, probe

LIMIT = 48 * 1024 * 1024


def api(method, **kw):
    tok = os.environ["TG_BOT_TOKEN"]
    r = requests.post(f"https://api.telegram.org/bot{tok}/{method}", timeout=(30, 900), **kw)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(f"Telegram {method}: {j}")
    return j


def chat():
    return os.environ["TG_ADMIN_CHAT_ID"]


def message(text):
    return api("sendMessage", data={"chat_id": chat(), "text": text[:4000], "parse_mode": "HTML", "disable_web_page_preview": True})


def fit_size(src, dst, height=None, mb=None):
    """Bot limitiga sig'dirish. mb — maqsadli hajm (uzun video ko'rinishi uchun ~30 MB: yuklash tez va ishonchli)."""
    d = probe(src)["dur"]
    target = (mb * 1024 * 1024) if mb else LIMIT
    kbps = max(300, int(target * 8 / 1024 / d * 0.92) - 192)
    vf = ["-vf", f"scale=-2:{height}"] if height else []
    ff("-i", src, *vf, "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps*1.3)}k",
       "-bufsize", f"{kbps*2}k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", dst)
    return dst


def send_video(path, caption, cover=None, tries=3):
    """Video yuborish; tarmoq uzilsa/timeout bo'lsa qayta uriniladi (har safar fayl boshidan ochiladi)."""
    info = probe(path)
    thumb = None
    if cover and Path(cover).exists():
        thumb = Path(path).with_name(Path(path).stem + "_thumb.jpg")
        ff("-i", cover, "-vf", "scale=320:320:force_original_aspect_ratio=decrease", "-q:v", 4, thumb)
    data = {"chat_id": chat(), "caption": caption[:1024], "parse_mode": "HTML", "supports_streaming": True,
            "width": info["w"], "height": info["h"], "duration": int(info["dur"]),
            **({"thumbnail": "attach://thumbnail"} if thumb else {})}
    last = None
    for i in range(tries):
        files = {"video": open(path, "rb")}
        if thumb:
            files["thumbnail"] = open(thumb, "rb")
        try:
            return api("sendVideo", data=data, files=files)
        except (requests.ConnectionError, requests.Timeout) as ex:
            last = ex
            time.sleep(15 * (i + 1))
        finally:
            for f in files.values():
                f.close()
    raise last


def send_doc(path, caption="", tries=3):
    for i in range(tries):
        try:
            with open(path, "rb") as f:
                return api("sendDocument", data={"chat_id": chat(), "caption": caption[:1024]}, files={"document": f})
        except (requests.ConnectionError, requests.Timeout):
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


