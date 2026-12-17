"""Seriya yordamchisi.
  python tools/series.py parts <seriya>            # qismlar ro'yxati (stem)
  python tools/series.py plan <seriya>             # GitHub Actions render matritsasi (JSON)
  python tools/series.py queue <seriya> <tag>      # state/queue.json ga yuborish jadvalini qo'shish
  python tools/series.py validate <seriya>         # JSON tekshiruvi (avtomatik sessiya push qilishdan oldin)
Seriya papkasi: episodes/<YYYY-MM-DD>-<nom>/  — sana = uzun videoning botga yuboriladigan kuni (dushanba/payshanba).
Shortslar shu kundan boshlab har kuni bittadan yuboriladi.
"""
import datetime, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FPS = 30


def parts(series):
    d = ROOT / "episodes" / series
    st = sorted(p.stem for p in d.glob(f"{series}__*.json"))
    return sorted(st, key=lambda s: (s.split("__")[1] != "long", s))


def load(stem):
    return json.loads((ROOT / "episodes" / stem.split("__")[0] / f"{stem}.json").read_text(encoding="utf-8"))


def plan(series):
    inc = []
    for st in parts(series):
        ep = load(st)
        long = ep.get("format") == "long"
        tl = ROOT / "output" / "long" / st / "timeline.json"
        dur = json.loads(tl.read_text())["sections"][-1]["end"] if tl.exists() else (270 if long else 30)
        chunks = max(1, round(dur / 22)) if long else 1          # ~22 s (660 kadr) har bir serverga
        w, h = (1920, 1080) if long else (1080, 1920)
        inc += [{"stem": st, "w": w, "h": h, "k": k, "m": chunks} for k in range(chunks)]
    return {"include": inc}


def queue(series, tag):
    qf = ROOT / "state" / "queue.json"
    q = json.loads(qf.read_text()) if qf.exists() else []
    have = {e["stem"] for e in q}
    day0 = datetime.date.fromisoformat(series[:10])
    shorts = [s for s in parts(series) if not s.endswith("__long")]
    items = [(f"{series}__long", day0)] + [(s, day0 + datetime.timedelta(days=i)) for i, s in enumerate(shorts)]
    for st, d in items:
        if st not in have:
            ep = load(st)
            q.append({"stem": st, "series": series, "format": ep.get("format"), "send_on": d.isoformat(),
                      "tag": tag, "title": (ep.get("meta", {}).get("titles") or [st])[0], "sent": False})
    q.sort(key=lambda e: (e["send_on"], e["format"] != "long"))
    qf.parent.mkdir(exist_ok=True)
    qf.write_text(json.dumps(q, indent=1, ensure_ascii=False), encoding="utf-8")
    return q


def validate(series):
    err = []
    try:
        datetime.date.fromisoformat(series[:10])
    except ValueError:
        err.append("papka nomi YYYY-MM-DD- bilan boshlanishi kerak")
    ps = parts(series)
    if not any(p.endswith("__long") for p in ps):
        err.append("__long.json yo'q")
    for st in ps:
        ep = load(st)
        for k in ("format", "hook_text", "sections", "meta"):
            if k not in ep:
                err.append(f"{st}: '{k}' yo'q")
        for s in ep.get("sections", []):
            if not s.get("text") or not s.get("scene"):
                err.append(f"{st}:{s.get('id')} text/scene yo'q")
        words = sum(len(s.get("text", "").split()) for s in ep.get("sections", []))
        if ep.get("format") == "long" and not 550 <= words <= 900:
            err.append(f"{st}: {words} so'z (uzun video uchun 550–900)")
        if ep.get("format") == "short" and not 45 <= words <= 110:
            err.append(f"{st}: {words} so'z (short uchun 45–110)")
    return err


if __name__ == "__main__":
    cmd, series = sys.argv[1], sys.argv[2].rstrip("/").split("/")[-1]
    if cmd == "parts":
        print("\n".join(parts(series)))
    elif cmd == "plan":
        print(json.dumps(plan(series)))
    elif cmd == "queue":
        for e in queue(series, sys.argv[3]):
            print(e["send_on"], e["stem"], "SENT" if e["sent"] else "")
    elif cmd == "validate":
        e = validate(series)
        print("\n".join(e) if e else "OK")
        sys.exit(1 if e else 0)
