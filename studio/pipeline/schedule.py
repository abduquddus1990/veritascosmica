"""Navbat: vaqti kelgan (publish_on <= bugun, Toshkent) va hali yuborilmagan epizodlarni render qilib botga yuboradi.

  python studio/pipeline/schedule.py --due            # GitHub Actions har kuni shu buyruqni bajaradi
  python studio/pipeline/schedule.py --slug <slug>    # bittasini majburan (qayta) yuborish
  python studio/pipeline/schedule.py --list           # navbatni ko'rish
"""
import argparse, datetime, json, sys, traceback
from common import all_episodes, load_episode, read_state, write_state, today
import render, deliver


def due(eps, st):
    t = today()
    return [e for e in eps if not e["slug"].startswith("_") and e["slug"] not in st and e.get("publish_on", "9999") <= t]


def run(ep, st, send=True):
    print(f"\n=== {ep['slug']} ({ep['format']}) ===", flush=True)
    video, report = render.render(ep)
    if send:
        deliver.deliver(ep, video, report)
    st[ep["slug"]] = {"sent_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                      "qa_ok": report["ok"], "duration": report["duration"]}
    write_state(st)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--slug")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--no-send", action="store_true")
    a = ap.parse_args()
    st = read_state()
    eps = list(all_episodes())
    if a.list:
        for e in eps:
            print(f"{e.get('publish_on','-'):10} {e.get('slot',''):5} {e['format']:5} {'SENT' if e['slug'] in st else '    '} {e['slug']}")
        return 0
    todo = [load_episode(a.slug)] if a.slug else (due(eps, st) if a.due else [])
    # avval uzun video (shortslar unga havola qiladi), keyin shortslar sana tartibida
    todo.sort(key=lambda e: (e.get("publish_on", ""), e["format"] != "long", e.get("slot", "")))
    fails = 0
    for ep in todo:
        try:
            run(ep, st, send=not a.no_send)
        except Exception as e:
            fails += 1
            traceback.print_exc()
            try:
                deliver.message(f"⛔ <b>{ep['slug']}</b> render/yuborishda xato:\n<code>{str(e)[:1500]}</code>")
            except Exception:
                pass
    if not todo:
        print("Bugun navbatda epizod yo'q.")
        nxt = sorted(e.get("publish_on", "") for e in eps if e["slug"] not in st and not e["slug"].startswith("_"))
        if not nxt:
            try:
                deliver.message("ℹ️ Veritas Studio: navbat bo'sh — yangi epizodlar yozilishi kerak.")
            except Exception:
                pass
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
