"""Shablon: "Asteroid shu hafta" — NASA/JPL CNEOS ma'lumotidan o'zbekcha + inglizcha 3D short (AI'siz).

  python tools/template_asteroid.py --music <cc0.mp3> [--out build/tpl] [--days 10] [--lang uz,en] [--fps 30]
Natija: build/tpl/asteroid_<des>_<lang>.mp4 + data.json
Ma'lumot: https://ssd-api.jpl.nasa.gov/cad.api (kalitsiz). O'lcham absolyut kattalikdan (H) albedo 0,05–0,25 bilan.
"""
import argparse, datetime as dt, http.server, json, math, os, socketserver, subprocess, sys, threading, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
AU, LD_KM = 149597870.7, 384400
MON_UZ = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"]
MON_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
REF = {"uz": [("avtobus", 12), ("9 qavatli uy", 30), ("Ozodlik haykali", 93), ("futbol maydoni", 105), ("Toshkent teleminorasi", 375)],
       "en": [("a bus", 12), ("a 10-storey building", 30), ("the Statue of Liberty", 93), ("a football field", 105), ("the Eiffel Tower", 330)]}


def fetch(days, start=None):
    """start — 'YYYY-MM-DD' (shu kundan boshlab days kun) yoki None (hozirdan)."""
    dmax = (dt.date.fromisoformat(start) + dt.timedelta(days=days)).isoformat() if start else f"+{days}"
    r = requests.get("https://ssd-api.jpl.nasa.gov/cad.api", timeout=60, params={
        "date-min": start or "now", "date-max": dmax, "dist-max": "0.05", "sort": "dist", "fullname": "true", "diameter": "true"})
    r.raise_for_status()
    j = r.json()
    return [dict(zip(j["fields"], row)) for row in j.get("data", [])]


def size_m(h):
    d = lambda p: 1329 / math.sqrt(p) * 10 ** (-h / 5) * 1000
    return d(0.25), d(0.05)                         # (kichik, katta)


def pick(rows):
    """Qiziqlik: katta va yaqin. ≥15 m bo'lganlar orasidan (D_max / LD) eng kattasi."""
    best = None
    for x in rows:
        lo, hi = size_m(float(x["h"]))
        if x.get("diameter"):
            lo = hi = float(x["diameter"]) * 1000
        ld = float(x["dist"]) * AU / LD_KM
        if hi < 15:
            continue
        sc = hi / max(ld, .05)
        if not best or sc > best[0]:
            best = (sc, x, lo, hi, ld)
    if not best:
        raise SystemExit("Yaqin kunlarda mos asteroid yo'q")
    return best[1:]


def rnd_size(v):
    return int(round(v, -1)) if v >= 30 else int(round(v))


def compare(lang, mean):
    name, m = min(REF[lang], key=lambda r: abs(math.log(mean / r[1])))
    k = mean / m
    if lang == "uz":
        if .8 <= k <= 1.25: return f"≈ {name} kattaligida"
        if k < .8: return f"{name}dan sal kichikroq"
        if k < 1.8: return f"{name}dan sal kattaroq"
        return f"≈ {k:.0f} ta {name} bo‘yi"
    if .8 <= k <= 1.25: return f"≈ the size of {name}"
    if k < .8: return f"a bit smaller than {name}"
    if k < 1.8: return f"a bit bigger than {name}"
    return f"≈ {k:.0f}× {name}"


def build(x, lo, hi, ld):
    name = x["fullname"].strip().strip("()") if x["fullname"].strip().startswith("(") else x["fullname"].strip()
    t = dt.datetime.strptime(x["cd"], "%Y-%b-%d %H:%M").replace(tzinfo=dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=5)))
    dist_km = float(x["dist"]) * AU
    v = float(x["v_rel"])
    lo_r, hi_r, mean = rnd_size(lo), rnd_size(hi), math.sqrt(lo * hi)
    tash_s, nyb_s = 270 / v, 306 / v
    near = ld < 1
    uz = {"locale": "uz-UZ", "sep": " ", "dec": ",", "brand": "KOINOT SARI", "handle": "@koinotsari", "earth": "Yer", "moon": "Oy",
          "k1": f"{t.day}-{MON_UZ[t.month - 1]} · NASA/JPL",
          "h1": (f"Asteroid Oydan ham <span class=y>yaqin</span> o‘tadi" if near else
                 f"<span class=y>{hi_r} metrgacha</span> asteroid Yer yonidan o‘tadi"),
          "h2": f"Kattaligi <span class=y>{lo_r}–{hi_r} m</span>", "c2": compare("uz", mean),
          "k3": "Yerga eng yaqin masofa", "u3": "km",
          "c3": (f"Oygacha masofaning {ld * 100:.0f}%" if near else f"≈ {ld:.1f} × Yer–Oy masofasi".replace(".", ",")),
          "k4": "Tezligi", "u4": "km/s", "c4": f"Toshkent → Samarqand: {tash_s:.0f} soniyada",
          "k5": f"{t.day}-{MON_UZ[t.month - 1]}, {t:%H:%M} (Toshkent vaqti)",
          "h5": "Yerga <span class=y>xavfi yo‘q</span>", "c5": "Orbitasi aniq hisoblangan",
          "cta": "Koinot yangiliklari uchun obuna bo‘ling",
          "src": "Ma’lumot: NASA/JPL CNEOS · O‘lcham yorqinligidan taxminiy<br>Yer va Oy o‘lchami masshtabda emas"}
    en = {"locale": "en-US", "sep": ",", "dec": ".", "brand": "VERITAS COSMICA", "handle": "@veritascosmica", "earth": "Earth", "moon": "Moon",
          "k1": f"{MON_EN[t.month - 1]} {t.day} · NASA/JPL data",
          "h1": (f"An asteroid will pass <span class=y>closer than the Moon</span>" if near else
                 f"A <span class=y>{hi_r}-meter</span> asteroid flies past Earth"),
          "h2": f"Size: <span class=y>{lo_r}–{hi_r} m</span>", "c2": compare("en", mean),
          "k3": "Closest distance to Earth", "u3": "km",
          "c3": (f"{ld * 100:.0f}% of the way to the Moon" if near else f"≈ {ld:.1f}× the Earth–Moon distance"),
          "k4": "Speed", "u4": "km/s", "c4": f"New York → Boston in {nyb_s:.0f} seconds",
          "k5": f"{MON_EN[t.month - 1]} {t.day} · {t.astimezone(dt.timezone.utc):%H:%M} UTC",
          "h5": "<span class=y>No danger</span> to Earth", "c5": "Its orbit is precisely known",
          "cta": "Follow for more space",
          "src": "Data: NASA/JPL CNEOS · Size estimated from brightness<br>Earth and Moon sizes not to scale"}
    return {"name": name, "ld": ld, "dist_km": dist_km, "v_kms": v, "size": [lo, hi], "cd_utc": x["cd"],
            "text": {"uz": uz, "en": en}}


class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True
    request_queue_size = 64


class Hh(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **kw): super().__init__(*a, directory=str(ROOT), **kw)
    def log_message(s, *a): pass


def render(data_rel, lang, out, fps, gpu):
    from playwright.sync_api import sync_playwright
    srv = Srv(("127.0.0.1", 0), Hh)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    args = ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"] if gpu else \
           ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
    with sync_playwright() as p:
        b = p.chromium.launch(args=args)
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/templates/asteroid/index.html?data={data_rel}&lang={lang}")
        try:
            pg.wait_for_function("window.ready===true", timeout=180000)
        except Exception:
            raise SystemExit("Sahifa tayyor bo'lmadi: " + " | ".join(errs[:5]))
        n = int(pg.evaluate("window.DUR") * fps)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(n):
            pg.evaluate(f"window.render({i / fps})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=94))
            if i % 150 == 0:
                print(f"  {lang} {i}/{n}  {time.time() - t0:.0f}s", flush=True)
        ff.stdin.close(); ff.wait(); b.close()
        if errs:
            print("  ⚠️ sahifa xatolari:", errs[:3])
    srv.shutdown()


def mux(video, music, out, dur):
    af = f"afade=t=in:d=0.6,afade=t=out:st={dur - 2.2:.2f}:d=2.2,loudnorm=I=-14:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-stream_loop", "-1", "-i", music, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--music", required=True)
    ap.add_argument("--out", default="build/tpl")
    ap.add_argument("--days", type=int, default=10)
    ap.add_argument("--lang", default="uz,en")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--cpu", action="store_true", help="GPU o'rniga swiftshader (server/Actions)")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    x, lo, hi, ld = pick(fetch(a.days))
    data = build(x, lo, hi, ld)
    dpath = out / "data.json"
    dpath.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Tanlandi: {data['name']}  {x['cd']} UTC  LD={ld:.2f}  {lo:.0f}–{hi:.0f} m  {data['v_kms']:.2f} km/s")
    rel = dpath.relative_to(ROOT).as_posix()
    for lang in a.lang.split(","):
        raw = out / f"raw_{lang}.mp4"
        render("../../" + rel, lang, raw, a.fps, not a.cpu)
        final = out / f"asteroid_{data['name'].replace(' ', '_')}_{lang}.mp4"
        mux(str(raw), a.music, str(final), 22.5)
        print("TAYYOR", final)


if __name__ == "__main__":
    sys.exit(main())
