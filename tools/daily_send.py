"""Har kuni 07:00 (Toshkent): navbatdagi uzun video va/yoki shortsni @YoutubeZanjirBot orqali yuborish.
  python tools/daily_send.py            # vaqti kelganlarni yuborish
  python tools/daily_send.py --dry      # nima yuborilishini ko'rsatish
ENV: TG_BOT_TOKEN, TG_ADMIN_CHAT_ID, GH_TOKEN, GITHUB_REPOSITORY
Fayllar GitHub Release'da (tag: ep-<seriya>). Uzun video > 50 MB → 720p ko'rinish + to'liq sifatga havola.
"""
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "py"))
from util import today                          # noqa: E402

REPO = os.environ.get("GITHUB_REPOSITORY", "abduquddus1990/veritascosmica")
QF = ROOT / "state" / "queue.json"


def fetch(tag, name, dest):
    subprocess.run(["gh", "release", "download", tag, "--repo", REPO, "-p", name, "-D", str(dest), "--clobber"], check=True)
    return dest / name


def main(dry=False):
    import telegram as tg
    q = json.loads(QF.read_text()) if QF.exists() else []
    t = today().isoformat()
    due = [e for e in q if not e["sent"] and e["send_on"] <= t]
    # kuniga ko'pi bilan: barcha vaqti kelgan uzun video + 1 ta short (orqada qolganlar ertaga)
    longs = [e for e in due if e["format"] == "long"]
    shorts = [e for e in due if e["format"] != "long"][:1]
    todo = longs + shorts
    if dry:
        for e in todo:
            print("SEND", e["send_on"], e["stem"])
        return 0
    tmp = ROOT / "build" / "send"
    tmp.mkdir(parents=True, exist_ok=True)
    for e in todo:
        st, tag = e["stem"], e["tag"]
        try:
            video = fetch(tag, f"{st}.mp4", tmp)
            meta = fetch(tag, f"{st}.md", tmp)
            cover = fetch(tag, f"{st}.jpg", tmp)
            if e["format"] == "long":
                url = f"https://github.com/{REPO}/releases/download/{tag}/{st}.mp4"
                prev = tg.fit_size(video, tmp / f"{st}_720.mp4", 720)
                tg.send_video(prev, f"🎬 <b>UZUN VIDEO</b> · {e['send_on']}\n<b>{e['title']}</b>\n\n⬇️ To'liq sifat (YouTube uchun): {url}", cover)
            else:
                v = video if video.stat().st_size <= tg.LIMIT else tg.fit_size(video, tmp / f"{st}_tg.mp4")
                tg.send_video(v, f"📱 <b>SHORTS</b> · {e['send_on']}\n<b>{e['title']}</b>", cover)
            tg.send_doc(meta, "📋 Sarlavha, tavsif, teglar")
            e["sent"] = True
        except Exception as ex:                                   # biri xato bo'lsa — qolganlari davom etadi
            tg.message(f"⛔ {st} yuborilmadi: <code>{str(ex)[:800]}</code>")
    QF.write_text(json.dumps(q, indent=1, ensure_ascii=False), encoding="utf-8")
    left = [e for e in q if not e["sent"]]
    if len([e for e in left if e["format"] != "long"]) < 2:
        tg.message("ℹ️ Navbatda 2 kundan kam short qoldi — yangi epizod hali tayyor emas. Rejalashtirilgan vazifani tekshir.")
    return 0


if __name__ == "__main__":
    sys.exit(main("--dry" in sys.argv))
