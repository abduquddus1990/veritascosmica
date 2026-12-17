"""Yangi tayyor bo'lgan epizod videolarini DARHOL @YoutubeZanjirBot ga yuborish (lokal, VS Code terminalidan).

  python tools/send_new.py                          # yangi release'lardagi hamma videoni yuborish
  python tools/send_new.py --dry                    # faqat nima yuborilishini ko'rsatish
  python tools/send_new.py --watch                  # har 10 daqiqada tekshirib turadi (Ctrl+C — to'xtatish)
  python tools/send_new.py --series 2026-12-21-voyager1   # bitta seriyani (qayta) yuborish

Sozlash: repo ildizida .env fayli (repoga KIRMAYDI, .gitignore da):
  TG_BOT_TOKEN=...
  TG_ADMIN_CHAT_ID=...
  GH_TOKEN=...            # ixtiyoriy: repo private bo'lsa yoki API limiti tugasa (github.com → Settings → Developer settings → token, faqat read)

Qanday ishlaydi: GitHub Release'larni (tag ep-<seriya>, produce.yml yaratadi) o'qiydi,
hali yuborilmaganlarini yuklab oladi va botga jo'natadi: uzun video → 720p ko'rinish + to'liq sifat havolasi, shortslar → to'g'ridan-to'g'ri.
Har videodan keyin .md (sarlavha, tavsif, teglar) ham yuboriladi.
Yuborilganlar: .cache/sent_local.json. Birinchi ishga tushishda faqat oxirgi 3 kundagi release'lar olinadi.
"""
import datetime, json, os, sys, time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "py"))

REPO = os.environ.get("GITHUB_REPOSITORY", "abduquddus1990/veritascosmica")
STATE = ROOT / ".cache" / "sent_local.json"
TMP = ROOT / "build" / "send_local"
POLL = 600  # --watch: necha soniyada bir tekshirish


def load_env():
    f = ROOT / ".env"
    if f.exists():
        for ln in f.read_text(encoding="utf-8").splitlines():
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    miss = [k for k in ("TG_BOT_TOKEN", "TG_ADMIN_CHAT_ID") if not os.environ.get(k)]
    if miss:
        sys.exit(f"⛔ .env da yo'q: {', '.join(miss)}")


def gh_headers(raw=False):
    h = {"Accept": "application/octet-stream" if raw else "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):
        h["Authorization"] = f"Bearer {os.environ['GH_TOKEN']}"
    return h


def releases():
    r = requests.get(f"https://api.github.com/repos/{REPO}/releases?per_page=30", headers=gh_headers(), timeout=60)
    r.raise_for_status()
    return [x for x in r.json() if x["tag_name"].startswith("ep-") and not x.get("draft")]


def download(asset, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size == asset["size"]:
        return dest
    with requests.get(asset["url"], headers=gh_headers(raw=True), stream=True, timeout=600) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return dest


def title_of(stem):
    p = ROOT / "episodes" / stem.split("__")[0] / f"{stem}.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))["meta"]["titles"][0]
    except Exception:
        return stem


def order(stem):
    part = stem.split("__")[-1]
    return (part != "long", part)


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8")), False
    return {"sent": []}, True


def save_state(st):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")


def run_once(dry=False, only=None):
    import telegram as tg
    st, first = load_state()
    sent = set(st["sent"])
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=3)
    todo = []
    for rel in releases():
        series = rel["tag_name"][3:]
        if only and series != only:
            continue
        if first and not only and datetime.datetime.fromisoformat(rel["published_at"].replace("Z", "+00:00")) < cutoff:
            continue
        assets = {a["name"]: a for a in rel["assets"]}
        for name in sorted((n for n in assets if n.endswith(".mp4")), key=lambda n: order(n[:-4])):
            stem = name[:-4]
            if stem in sent and not only:
                continue
            todo.append((rel["tag_name"], stem, assets))
    if not todo:
        print("Yangi video yo'q.")
        return 0
    for tag, stem, _ in todo:
        print(("DRY  " if dry else "SEND ") + stem)
    if dry:
        return 0
    n = 0
    for tag, stem, assets in todo:
        try:
            video = download(assets[f"{stem}.mp4"], TMP / f"{stem}.mp4")
            cover = download(assets[f"{stem}.jpg"], TMP / f"{stem}.jpg") if f"{stem}.jpg" in assets else None
            title = title_of(stem)
            if stem.endswith("__long"):
                url = f"https://github.com/{REPO}/releases/download/{tag}/{stem}.mp4"
                v = video if video.stat().st_size <= tg.LIMIT else tg.fit_size(video, TMP / f"{stem}_720.mp4", 720)
                tg.send_video(v, f"🎬 <b>UZUN VIDEO</b>\n<b>{title}</b>\n\n⬇️ To'liq sifat (YouTube uchun): {url}", cover)
            else:
                v = video if video.stat().st_size <= tg.LIMIT else tg.fit_size(video, TMP / f"{stem}_tg.mp4")
                tg.send_video(v, f"📱 <b>SHORTS</b>\n<b>{title}</b>", cover)
            if f"{stem}.md" in assets:
                tg.send_doc(download(assets[f"{stem}.md"], TMP / f"{stem}.md"), "📋 Sarlavha, tavsif, teglar")
            sent.add(stem)
            st["sent"] = sorted(sent)
            save_state(st)                      # har videodan keyin saqlanadi — uzilsa, takror yuborilmaydi
            n += 1
            print("  ✓", stem)
        except Exception as ex:
            print("  ⛔", stem, ex)
            try:
                tg.message(f"⛔ {stem} yuborilmadi: <code>{str(ex)[:800]}</code>")
            except Exception:
                pass
    print(f"Yuborildi: {n}/{len(todo)}")
    return 0


def main():
    args = sys.argv[1:]
    load_env()
    only = args[args.index("--series") + 1] if "--series" in args else None
    if "--watch" not in args:
        return run_once("--dry" in args, only)
    print(f"Kuzatish boshlandi: har {POLL // 60} daqiqada tekshiradi. To'xtatish: Ctrl+C")
    while True:
        try:
            run_once("--dry" in args, only)
        except Exception as ex:
            print("Xato (keyingi tekshiruvda qayta urinadi):", ex)
        time.sleep(POLL)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nTo'xtatildi.")
