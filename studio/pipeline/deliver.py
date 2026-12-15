"""Tayyor videoni @YoutubeZanjirBot orqali admin chatiga yuborish (sen qo'lda YouTube'ga yuklaysan).

ENV: TG_BOT_TOKEN, TG_ADMIN_CHAT_ID  (GitHub Secrets)
Bot API cheklovi: sendVideo ≤ 50 MB.
  Shorts  — kerak bo'lsa bitreyt bilan siqiladi (vertikal 1080p 40 s ~ 15–30 MB, odatda siqish shart emas).
  Uzun    — to'liq sifatli fayl GitHub Release'ga yuklanadi, botga: havola + 720p ko'rinish + meta.md.
"""
import os, subprocess, json
from pathlib import Path
import requests
from common import ff, probe

LIMIT = 48 * 1024 * 1024


def api(method, **kw):
    tok = os.environ["TG_BOT_TOKEN"]
    r = requests.post(f"https://api.telegram.org/bot{tok}/{method}", timeout=600, **kw)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(f"Telegram {method}: {j}")
    return j


def chat():
    return os.environ["TG_ADMIN_CHAT_ID"]


def message(text):
    return api("sendMessage", data={"chat_id": chat(), "text": text[:4000], "parse_mode": "HTML", "disable_web_page_preview": True})


def fit_size(src, dst, height=None):
    d = probe(src)["dur"]
    kbps = int(LIMIT * 8 / 1024 / d * 0.92) - 192
    vf = ["-vf", f"scale=-2:{height}"] if height else []
    ff("-i", src, *vf, "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps*1.3)}k",
       "-bufsize", f"{kbps*2}k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", dst)
    return dst


def send_video(path, caption, cover=None):
    info = probe(path)
    thumb = None
    if cover and Path(cover).exists():
        thumb = Path(path).with_name("thumb.jpg")
        ff("-i", cover, "-vf", "scale=320:320:force_original_aspect_ratio=decrease", "-q:v", 4, thumb)
    files = {"video": open(path, "rb")}
    if thumb:
        files["thumbnail"] = open(thumb, "rb")
    try:
        return api("sendVideo", data={"chat_id": chat(), "caption": caption[:1024], "parse_mode": "HTML",
                                      "supports_streaming": True, "width": info["w"], "height": info["h"],
                                      "duration": int(info["dur"]), **({"thumbnail": "attach://thumbnail"} if thumb else {})}, files=files)
    finally:
        for f in files.values():
            f.close()


def send_doc(path, caption=""):
    with open(path, "rb") as f:
        return api("sendDocument", data={"chat_id": chat(), "caption": caption[:1024]}, files={"document": f})


def release(ep, video):
    tag = f"ep-{ep['slug']}"
    repo = os.environ.get("GITHUB_REPOSITORY", "abduquddus1990/veritascosmica")
    subprocess.run(["gh", "release", "create", tag, str(video), "--repo", repo, "--title", ep.get("meta", {}).get("titles", [ep["slug"]])[0][:100],
                    "--notes", "Veritas Cosmica master fayl (YouTube'ga yuklash uchun)."], check=True)
    return f"https://github.com/{repo}/releases/download/{tag}/{Path(video).name}"


def deliver(ep, video, report):
    out = Path(video).parent
    m = ep.get("meta", {})
    title = (m.get("titles") or [ep["slug"]])[0]
    short = ep["format"] == "short"
    qa_line = "✅ QA ok" if report["ok"] else "⛔ QA xato: " + "; ".join(report["errors"])
    if report.get("warnings"):
        qa_line += "\n⚠️ " + "; ".join(report["warnings"][:3])
    head = (f"{'📱 SHORTS' if short else '🎬 UZUN VIDEO'} · {ep.get('publish_on','')} {ep.get('slot','')}\n"
            f"<b>{title}</b>\n{report['duration']}s · {report['size']} · {report['lufs']} LUFS\n{qa_line}")
    if short:
        v = video if Path(video).stat().st_size <= LIMIT else fit_size(video, out / "tg.mp4")
        send_video(v, head, out / "cover.jpg")
    else:
        url = release(ep, video)
        prev = fit_size(video, out / "preview720.mp4", 720)
        send_video(prev, head + f"\n\n⬇️ To'liq sifat (YouTube uchun): {url}", out / "cover.jpg")
    send_doc(out / "meta.md", "📋 Sarlavha, tavsif, teglar, pinned comment")
    send_doc(out / "cover.jpg", "🖼 Muqova kadri")


if __name__ == "__main__":
    import sys
    from common import load_episode, BUILD
    ep = load_episode(sys.argv[1])
    out = BUILD / ep["slug"]
    deliver(ep, out / f"{ep['slug']}.mp4", json.loads((out / "qa.json").read_text()))
