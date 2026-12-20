"""Jadval bo'yicha nashr: @YoutubeZanjirBot + @veritascosmica YouTube (Toshkent vaqti).

  Uzun video  — dushanba va payshanba 21:00
  Short       — har kuni 21:00 (bittadan)
  8-short     — yakshanba 00:00
Haftada 2 epizod × 4 short = 8 slot. Shortslar navbat tartibida (seriya sanasi, s1, s2…) chiqadi,
lekin hech bir short o'z uzun videosidan oldin chiqmaydi.

  python tools/publish.py                       # hozirgi slot (cron 20:30 da chaqiradi, 21:00 gacha kutadi)
  python tools/publish.py --dry                 # hozirgi slotda nima chiqishini ko'rsatish
  python tools/publish.py --plan [kun]          # keyingi N kunlik jadval (standart 14), hech narsa yubormaydi
  python tools/publish.py --now short|long      # navbatdagi short/uzunni DARHOL chiqarish (qo'lda)
  python tools/publish.py --at "2026-12-17 20:30" --dry    # vaqtni simulyatsiya qilish (sinov)
ENV: TG_BOT_TOKEN, TG_ADMIN_CHAT_ID, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, YT_CHANNEL_ID
     VC_STATE_DIR — berilsa (Zanjir serveri), nashr holati shu papkada saqlanadi; repo state/queue.json faqat o'qiladi.
YouTube sozlanmagan bo'lsa — faqat botga yuboradi va "qo'lda yukla" deb yozadi.
Ishga tushirish: Zanjir serveridagi cron (deploy/vps_publish.sh) — GitHub cron soatlab kechikadi.
"""
import datetime as dt, json, os, re, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "py"))
from util import TZ, TEXTURE_CREDIT                           # noqa: E402

REPO = os.environ.get("GITHUB_REPOSITORY", "abduquddus1990/veritascosmica")
QF = ROOT / "state" / "queue.json"
STATE_DIR = Path(os.environ["VC_STATE_DIR"]) if os.environ.get("VC_STATE_DIR") else None
SF = (STATE_DIR or ROOT / "state") / "slots.json"
PF = STATE_DIR / "published.json" if STATE_DIR else None     # stem -> nashr holati (server rejimi)
FIELDS = ("sent", "tg", "yt", "yt_err", "thumb_err", "published", "tried", "skip")
LONG_DAYS = (0, 3)                     # dushanba, payshanba
EARLY = dt.timedelta(minutes=75)       # slotdan qancha oldin ishga tushish mumkin (yuklab, kutib turadi)
LATE = dt.timedelta(hours=6)           # cron kechiksa — shu muddatgacha baribir chiqariladi


# ---------- jadval ----------
def slots_around(now):
    """now atrofidagi slotlar: (key, vaqt, uzun_bormi)."""
    out = []
    for k in range(-1, 15):
        d = now.date() + dt.timedelta(days=k)
        if d.weekday() == 6:
            t = dt.datetime.combine(d, dt.time(0, 0), TZ)
            out.append((f"{d}_0000", t, False))
        t = dt.datetime.combine(d, dt.time(21, 0), TZ)
        out.append((f"{d}_2100", t, d.weekday() in LONG_DAYS))
    return sorted(out, key=lambda s: s[1])


def current_slot(now, done):
    for key, t, has_long in slots_around(now):
        if key not in done and t - EARLY <= now <= t + LATE:
            return key, t, has_long
    return None


# ---------- navbat ----------
def load():
    q = json.loads(QF.read_text(encoding="utf-8")) if QF.exists() else []
    s = json.loads(SF.read_text(encoding="utf-8")) if SF.exists() else {"done": []}
    if PF:
        pub = json.loads(PF.read_text(encoding="utf-8")) if PF.exists() else {}
        for e in q:
            e.update(pub.get(e["stem"], {}))
    return q, s


def save(q, s):
    s["done"] = sorted(s["done"])[-120:]
    SF.parent.mkdir(parents=True, exist_ok=True)
    SF.write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8")
    if PF:
        pub = {e["stem"]: {k: e[k] for k in FIELDS if k in e} for e in q if any(k in e for k in FIELDS if k != "sent") or e["sent"]}
        PF.write_text(json.dumps(pub, indent=1, ensure_ascii=False), encoding="utf-8")
    else:
        QF.write_text(json.dumps(q, indent=1, ensure_ascii=False), encoding="utf-8")


def key(e):
    return (e["series"], e["stem"])


def pick(q, has_long, day, want_short=True):
    """Shu slotda chiqadigan elementlar: [uzun?] + [short?].
    Uzun video o'z kunida (dush/pay) chiqadi; kechikkani (sanasi o'tgan, chiqmagan) — istalgan 21:00 slotida.
    Short o'z uzun videosi chiqqandan (yoki chiqarishga urinilgandan) keyin chiqadi — bitta xato zanjirni to'xtatmaydi."""
    todo = []
    longs = sorted((e for e in q if e["format"] == "long" and not e["sent"] and not e.get("skip")
                    and (e["series"][:10] < day.isoformat() or (has_long and e["series"][:10] == day.isoformat()))), key=key)
    if has_long or longs:
        todo += longs[:1]
    if want_short:
        live = {e["series"] for e in q if e["format"] == "long" and (e["sent"] or e.get("tried") or e in todo)}
        shorts = sorted((e for e in q if e["format"] != "long" and not e["sent"] and not e.get("skip")
                         and e["series"] in live), key=key)
        todo += shorts[:1]
    return todo


# ---------- fayllar ----------
def fetch(tag, name, dest):
    """Public release'dan to'g'ridan-to'g'ri yuklab olish (gh shart emas)."""
    import requests
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / name
    with requests.get(f"https://github.com/{REPO}/releases/download/{tag}/{name}", stream=True, timeout=(30, 600)) as r:
        r.raise_for_status()
        with open(out, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return out


def md_section(md, title):
    m = re.search(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1).strip() if m else ""


def episode(stem):
    p = ROOT / "episodes" / stem.split("__")[0] / f"{stem}.json"
    return json.loads(p.read_text(encoding="utf-8"))


# ---------- nashr ----------
def publish(todo, at, tg, yt, wait=True):
    """1) YouTube'ga yuklash (publishAt = slot vaqti)  2) slot vaqtigacha kutish  3) botga yuborish."""
    tmp = ROOT / "build" / "publish"
    tok = None
    if yt.configured():
        try:
            tok = yt.access_token()
            yt.check_channel(tok)
        except Exception as ex:
            tok = None
            tg.message(f"⛔ <b>YouTube ulanmadi</b> — videolar faqat botga ketadi, qo'lda yukla.\n<code>{str(ex)[:700]}</code>")
    ready = []
    for e in todo:
        st, tag = e["stem"], e["tag"]
        try:
            f = {"mp4": fetch(tag, f"{st}.mp4", tmp), "md": fetch(tag, f"{st}.md", tmp)}
            try:
                f["jpg"] = fetch(tag, f"{st}.jpg", tmp)
            except Exception:
                f["jpg"] = None
        except Exception as ex:
            tg.message(f"⛔ {st}: release fayllari olinmadi — <code>{str(ex)[:500]}</code>")
            continue
        meta = episode(st).get("meta", {})
        md = f["md"].read_text(encoding="utf-8")
        e["yt"] = None
        if tok:
            try:
                now = dt.datetime.now(TZ)
                pub = at.astimezone(dt.timezone.utc) if at - now > dt.timedelta(minutes=6) else None
                desc = md_section(md, "Tavsif")
                if "Solar System Scope" not in desc:
                    desc += "\n" + TEXTURE_CREDIT
                vid = yt.upload(tok, f["mp4"], e["title"], desc, meta.get("tags"),
                                publish_at=pub, short=e["format"] != "long")
                e["yt"] = vid
                if e["format"] == "long" and f["jpg"]:
                    err = yt.set_thumbnail(tok, vid, f["jpg"])
                    if err:
                        e["thumb_err"] = err
            except Exception as ex:
                e["yt_err"] = str(ex)[:300]
                tg.message(f"⛔ <b>YouTube'ga yuklanmadi:</b> {st}\n<code>{str(ex)[:700]}</code>\nBotdagi videoni qo'lda yukla.")
        ready.append((e, f, meta))

    if wait:
        left = (at - dt.datetime.now(TZ)).total_seconds()
        if left > 0:
            print(f"⏳ {int(left // 60)} daqiqa kutilmoqda — {at:%H:%M} da botga yuboriladi")
            time.sleep(left)

    for e, f, meta in ready:
        st = e["stem"]
        long = e["format"] == "long"
        if e.get("yt"):
            url = f"https://youtu.be/{e['yt']}" if long else f"https://youtube.com/shorts/{e['yt']}"
            ytl = f"▶️ YouTube: {url}"
        elif tok:
            ytl = "⚠️ YouTube'ga yuklanmadi — qo'lda yukla"
        else:
            ytl = "📤 YouTube avtomatik ulanmagan — qo'lda yukla"
        pin = meta.get("pinned_comment", "")
        pin = f"\n\n📌 Pinned comment:\n<code>{pin}</code>" if pin else ""
        try:
            if long:
                full = f"https://github.com/{REPO}/releases/download/{e['tag']}/{st}.mp4"
                v = tg.fit_size(f["mp4"], f["mp4"].with_name(f"{st}_720.mp4"), 720, mb=30)
                cap = f"🎬 <b>UZUN VIDEO</b> · {at:%a %d.%m %H:%M}\n<b>{e['title']}</b>\n\n{ytl}\n⬇️ To'liq sifat: {full}{pin}"
            else:
                v = f["mp4"] if f["mp4"].stat().st_size <= tg.LIMIT else tg.fit_size(f["mp4"], f["mp4"].with_name(f"{st}_tg.mp4"))
                cap = f"📱 <b>SHORTS</b> · {at:%a %d.%m %H:%M}\n<b>{e['title']}</b>\n\n{ytl}{pin}"
            try:
                tg.send_video(v, cap, f["jpg"])
            except Exception as ex:                    # video o'tmasa — kamida havolalar boradi
                tg.message(cap + f"\n\n⚠️ Video faylni botga yuklab bo'lmadi ({str(ex)[:150]}) — yuqoridagi havoladan ol.")
            tg.send_doc(f["md"], "📋 Sarlavha, tavsif, teglar")
            e["tg"] = True
        except Exception as ex:
            e["tg"] = False
            try:
                tg.message(f"⛔ {st} botga yuborilmadi: <code>{str(ex)[:700]}</code>")
            except Exception:
                pass
        e["tried"] = at.isoformat(timespec="minutes")
        if e.get("yt") or e.get("tg"):                 # ikkalasi ham o'xshamasa — keyingi slotda qayta uriniladi
            e["sent"] = True
            e["published"] = at.isoformat(timespec="minutes")
        print(("✓ " if e["sent"] else "⛔ ") + st, "yt=" + str(e.get("yt")), "tg=" + str(e.get("tg")))


def warn_low(q, tg, has_long, todo):
    if has_long and not any(e["format"] == "long" for e in todo) and not any(
            e["format"] == "long" and e["series"][:10] < str(dt.date.today()) and not e["sent"] for e in q):
        tg.message("⚠️ Bugun uzun video kuni, lekin navbatda tayyor uzun video yo'q. Rejalashtirilgan sessiya / produce.yml ni tekshir.")
    if not any(e["format"] != "long" for e in todo):
        tg.message("⚠️ Bu slotda chiqadigan short yo'q (navbat bo'sh yoki keyingi uzun video hali chiqmagan).")
    if sum(1 for e in q if e["format"] != "long" and not e["sent"] and not e.get("skip")) < 2:
        tg.message("ℹ️ Navbatda 2 tadan kam short qoldi — yangi epizod hali tayyor emas.")


def plan(now, days):
    q, s = load()
    q = json.loads(json.dumps(q))
    done = set(s["done"])
    end = now + dt.timedelta(days=days)
    for k, t, has_long in slots_around(now):
        if t < now - LATE or t > end or k in done:
            continue
        todo = pick(q, has_long, t.date())
        for e in todo:
            e["sent"] = True
        names = ", ".join(e["stem"] for e in todo) or "- (bo'sh)"
        print(f"{t:%a %Y-%m-%d %H:%M}  {'UZUN+SHORT' if has_long else 'SHORT':10}  {names}")


def main(argv):
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")   # Windows konsoli (cp1252) emoji bilan yiqilmasin
    now = dt.datetime.fromisoformat(argv[argv.index("--at") + 1]).replace(tzinfo=TZ) if "--at" in argv else dt.datetime.now(TZ)
    if "--plan" in argv:
        i = argv.index("--plan")
        plan(now, int(argv[i + 1]) if len(argv) > i + 1 and argv[i + 1].isdigit() else 14)
        return 0
    dry = "--dry" in argv
    q, s = load()
    if "--now" in argv:
        what = argv[argv.index("--now") + 1]
        todo = pick(q, what == "long", now.date() + dt.timedelta(days=400), want_short=what != "long")
        slot = None
        at, has_long = now, what == "long"
    else:
        slot = current_slot(now, set(s["done"]))
        if not slot:
            print("Hozir slot vaqti emas (yoki bu slot allaqachon bajarilgan).")
            return 0
        k, at, has_long = slot
        todo = pick(q, has_long, at.date())
    print(f"Slot: {at:%a %Y-%m-%d %H:%M}", "| " + (", ".join(e["stem"] for e in todo) or "bo'sh"))
    if dry:
        return 0
    import telegram as tg, youtube as yt
    if todo:
        publish(todo, at, tg, yt, wait=slot is not None)
    if slot:
        warn_low(q, tg, has_long, todo)
        s["done"].append(slot[0])
    save(q, s)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
