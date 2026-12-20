"""Shablon videolar navbati (AI'siz, API to'lovisiz): reja → render (GitHub Actions) → nashr (Zanjir serveri).

  python tools/tpl.py plan [N]                       keyingi N slot (Toshkent vaqti)
  python tools/tpl.py render <id> [--cpu] [--gpu]    bitta videoni render (build/tpl/<id>_{uz,en}.mp4, ovozsiz)
  python tools/tpl.py build --ahead 2 [--cpu] [--max 6] [--upload]
                                                     keyingi N kunlik slotlardan Release 'tpl' da yo'qlarini render (CI)
  python tools/tpl.py publish [--at "YYYY-MM-DD HH:MM"] [--dry]
                                                     serverda: joriy slot videosiga CC0 musiqa qo'shib botga (+YouTube)

Jadval: har kuni 05:00 va 22:30 (Toshkent). Dushanba 22:30 — "Asteroid shu hafta" (JPL CNEOS), qolgan slotlar —
templates/bank/facts.json dan tartib bilan (bankka faqat OXIRIGA qo'shiladi — tartib o'zgarsa jadval siljiydi).
Ikki til: uz → Koinot sari (botga, Instagram uchun qo'lda), en → @veritascosmica YouTube.
YouTube avval o'chiq: bot 6 slot ketma-ket xatosiz olgach o'zi yoqiladi va eski Koinot→Veritas navbati
(Zanjir bot_controls.veritas_youtube_enabled) o'chiriladi.
"""
import argparse, datetime as dt, hashlib, json, os, re, subprocess, sys, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "py"))
sys.path.insert(0, str(ROOT / "tools"))
from util import TZ                                   # noqa: E402

REPO = "abduquddus1990/veritascosmica"
TAG = "tpl"
START = dt.date(2026, 12, 21)
SLOTS = [(5, 0), (22, 30)]
AST_SLOT = (0, (22, 30))                              # dushanba 22:30
DUR_PLANET = 15
PROMOTE_AFTER = 6
BANK = ROOT / "templates" / "bank" / "facts.json"
STATE = Path(os.environ.get("VC_STATE_DIR", ROOT / "state"))
NAMES = {"venus": ("Venera", "Venus"), "mars": ("Mars", "Mars"), "jupiter": ("Yupiter", "Jupiter"), "saturn": ("Saturn", "Saturn"),
         "uranus": ("Uran", "Uranus"), "neptune": ("Neptun", "Neptune"), "mercury": ("Merkuriy", "Mercury"), "moon": ("Oy", "The Moon"),
         "pluto": ("Pluton", "Pluto"), "sun": ("Quyosh", "The Sun")}
BRAND = {"uz": dict(brand="KOINOT SARI", handle="@koinotsari", sep=" ", dec=",", k1="Bilasizmi?",
                    cta="Koinot sirlari uchun obuna bo‘ling", src="Ma’lumot: NASA · Vizual kod bilan yaratilgan"),
         "en": dict(brand="VERITAS COSMICA", handle="@veritascosmica", sep=",", dec=".", k1="Did you know?",
                    cta="Follow for more space", src="Data: NASA · Visuals generated with code")}
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ---------------------------------------------------------------- jadval
def bank():
    return json.loads(BANK.read_text(encoding="utf-8"))


def slots(start, end):
    """[start, end) oralig'idagi slotlar: (datetime, id). Indeks START dan hisoblanadi — deterministik."""
    facts = bank()
    j, d, out = 0, START, []
    while d <= end.date():
        for hm in SLOTS:
            at = dt.datetime(d.year, d.month, d.day, *hm, tzinfo=TZ)
            if (d.weekday(), hm) == AST_SLOT:
                iid = f"ast-{d.isoformat()}"
            else:
                f = facts[j % len(facts)]
                iid = f["id"] + (f"-r{j // len(facts)}" if j >= len(facts) else "")
                j += 1
            if start <= at < end:
                out.append((at, iid))
        d += dt.timedelta(days=1)
    return out


def fact(iid):
    m = re.fullmatch(r"(.+?)(?:-r(\d+))?", iid)
    base, rep = m.group(1), int(m.group(2) or 0)
    for i, f in enumerate(bank()):
        if f["id"] == base:
            return f, i, rep
    raise SystemExit(f"Bankda yo'q: {iid}")


def fmt(n, dec, sep, dsep, raw=False):
    s = f"{abs(n):.{dec}f}"
    i, _, f = s.partition(".")
    if not raw:
        i = re.sub(r"\B(?=(\d{3})+(?!\d))", sep, i)
    return ("−" if n < 0 else "") + i + (dsep + f if f else "")


def plain(h):
    return re.sub(r"</?y>", "", h)


# ---------------------------------------------------------------- element (matn + meta)
def planet_item(iid):
    f, idx, rep = fact(iid)
    txt, meta = {}, {}
    for lang in ("uz", "en"):
        t = dict(BRAND[lang], **f[lang])
        t["name"] = NAMES[f["body"]][0 if lang == "uz" else 1]
        t["h3"] = t["h3"].replace("<y>", "<span class=y>").replace("</y>", "</span>")
        t["raw"] = bool(f.get("raw"))
        txt[lang] = t
        num = fmt(f["n2"], f.get("d2", 0), t["sep"], t["dec"], f.get("raw"))
        meta[lang] = {"name": t["name"], "s1": f[lang]["s1"], "line2": f"{f[lang]['k2']}: {num} {f[lang]['u2']}".strip() + f". {f[lang]['c2']}.",
                      "line3": f"{plain(f[lang]['h3'])}. {f[lang]['c3']}."}
    en, uz = meta["en"], meta["uz"]
    name_en = en["name"].replace("The ", "")
    return ({"body": f["body"], "seed": idx + rep * 5, "n2": f["n2"], "d2": f.get("d2", 0), "text": txt},
            {"id": iid, "kind": "planet", "dur": DUR_PLANET,
             "title_en": f"{name_en}: {en['s1']}"[:95],
             "desc_en": f"{en['s1']}.\n\n{en['line2']}\n{en['line3']}\n\nData: NASA Science (science.nasa.gov)\n"
                        "Visuals: procedural 3D generated entirely with code — no textures, no stock footage. 3D engine: three.js (MIT).",
             "tags": [name_en, f"{name_en} facts", "space facts", "astronomy", "solar system", "planets", "space", "science", "universe"],
             "hashtags": f"#space #{name_en.lower().replace(' ', '')} #astronomy #solarsystem",
             "comment": f.get("q") or f"What surprised you most about {name_en}? 👇",
             "caption_uz": f"{uz['name']}: {uz['s1']}\n\n{uz['line2']}\n{uz['line3']}\n\nMa’lumot: NASA · Vizual kod bilan yaratilgan\n"
                           f"#koinot #{uz['name'].lower()} #astronomiya #fakt"})


def asteroid_item(iid):
    import template_asteroid as ta
    day = iid[4:]
    x, lo, hi, ld = ta.pick(ta.fetch(8, start=day))
    d = ta.build(x, lo, hi, ld)
    t = dt.datetime.strptime(x["cd"], "%Y-%b-%d %H:%M")
    hi_r = ta.rnd_size(hi)
    near = ld < 1
    en_t = (f"Asteroid {d['name']} will pass closer than the Moon" if near else
            f"A {hi_r}-meter asteroid flies past Earth — {d['name']}")
    return (d, {"id": iid, "kind": "asteroid", "dur": 22.5, "title_en": en_t[:95],
                "desc_en": f"Asteroid {d['name']} passes Earth on {ta.MON_EN[t.month - 1]} {t.day}, {t:%H:%M} UTC.\n\n"
                           f"Estimated size: {ta.rnd_size(lo)}–{hi_r} m (from its brightness)\n"
                           f"Closest distance: {d['dist_km']:,.0f} km (≈ {ld:.2f} lunar distances)\n"
                           f"Speed: {d['v_kms']:.1f} km/s\nNo danger to Earth — its orbit is precisely known.\n\n"
                           "Data: NASA/JPL CNEOS Close Approach Data (cneos.jpl.nasa.gov)\n"
                           "Visuals: 3D generated with code. Earth imagery: NASA Visible Earth. 3D engine: three.js (MIT).",
                "tags": ["asteroid", "near earth asteroid", d["name"], "asteroid flyby", "NASA JPL", "space news", "astronomy", "planetary defense"],
                "hashtags": "#asteroid #space #astronomy #nasa",
                "comment": "Would you want a telescope view of this one? 👇",
                "caption_uz": f"Asteroid {d['name']} — {t.day}-{ta.MON_UZ[t.month - 1]}\n\nKattaligi: {ta.rnd_size(lo)}–{hi_r} m\n"
                              f"Eng yaqin masofa: {d['dist_km']:,.0f} km".replace(",", " ") +
                              f"\nTezligi: {d['v_kms']:.1f} km/s".replace(".", ",") +
                              "\nYerga xavfi yo‘q.\n\nMa’lumot: NASA/JPL CNEOS\n#koinot #asteroid #astronomiya"})


# ---------------------------------------------------------------- render
def browser(cpu):
    from playwright.sync_api import sync_playwright
    import render_page as rp
    srv = rp.Srv(("127.0.0.1", 0), rp.Hh)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    args = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if cpu else \
           ["--use-angle=d3d11", "--ignore-gpu-blocklist"]
    pw = sync_playwright().start()
    return srv, pw, pw.chromium.launch(args=args)


def capture(b, port, page, out, fps, under=None):
    """page'ni kadrma-kadr suratga oladi. under berilsa — shaffof PNG kadrlar shu video ustiga qo'yiladi."""
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.goto(f"http://127.0.0.1:{port}/{page}")
    try:
        pg.wait_for_function("window.ready===true", timeout=240000)
    except Exception:
        raise SystemExit(f"Sahifa tayyor bo'lmadi ({page}): " + " | ".join(errs[:5]))
    n = int(round(pg.evaluate("window.DUR") * fps))
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    if under:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(under), "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-",
               "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p"] + enc
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-"] + enc
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        pg.evaluate(f"window.render({i / fps})")
        ff.stdin.write(pg.screenshot(type="png", omit_background=True) if under else pg.screenshot(type="jpeg", quality=94))
        if i % 90 == 0:
            print(f"    {Path(out).name} {i}/{n}  {time.time() - t0:.0f}s", flush=True)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit(f"ffmpeg xato: {out}")
    pg.close()
    if errs:
        print("    ⚠️ sahifa xatolari:", errs[:3])
    print(f"    ✓ {Path(out).name}: {n} kadr, {time.time() - t0:.0f}s", flush=True)


def render(iid, out_dir, cpu=True, fps=30, langs=("uz", "en")):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data, meta = asteroid_item(iid) if iid.startswith("ast-") else planet_item(iid)
    dpath = out_dir / f"{iid}.data.json"
    dpath.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / f"{iid}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    rel = "../../" + dpath.resolve().relative_to(ROOT).as_posix()
    srv, pw, b = browser(cpu)
    port = srv.server_address[1]
    try:
        if meta["kind"] == "planet":
            base = out_dir / f"{iid}_3d.mp4"
            capture(b, port, f"templates/planet/index.html?data={rel}&mode=3d", base, fps)
            for lang in langs:
                capture(b, port, f"templates/planet/index.html?data={rel}&mode=ui&lang={lang}", out_dir / f"{iid}_{lang}.mp4", fps, under=base)
            base.unlink()
        else:
            for lang in langs:
                capture(b, port, f"templates/asteroid/index.html?data={rel}&lang={lang}", out_dir / f"{iid}_{lang}.mp4", fps)
    finally:
        b.close(); pw.stop(); srv.shutdown()
    return [out_dir / f"{iid}_{l}.mp4" for l in langs] + [out_dir / f"{iid}.json"]


# ---------------------------------------------------------------- Release
def gh_assets():
    import requests
    h = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {}
    r = requests.get(f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}", headers=h, timeout=60)
    if r.status_code == 404:
        return set()
    r.raise_for_status()
    return {a["name"] for a in r.json()["assets"]}


def asset_url(name):
    return f"https://github.com/{REPO}/releases/download/{TAG}/{name}"


def todo_list(ahead, mx):
    now = dt.datetime.now(TZ)
    have = gh_assets()
    return [iid for at, iid in slots(now - dt.timedelta(hours=1), now + dt.timedelta(days=ahead))
            if f"{iid}.json" not in have][:mx]


def cmd_build(a):
    todo = todo_list(a.ahead, a.max)
    print(f"Render navbati ({len(todo)}): {', '.join(todo) or '—'}")
    fails = []
    for iid in todo:
        try:
            files = render(iid, ROOT / "build" / "tpl", cpu=not a.gpu)
            if a.upload:      # json oxirida — u "tayyor" belgisi
                subprocess.run(["gh", "release", "upload", TAG, "--clobber", "-R", REPO] + [str(x) for x in files], check=True)
                print(f"  ⬆ {iid} yuklandi")
        except SystemExit as ex:
            fails.append(f"{iid}: {ex}")
        except Exception as ex:
            fails.append(f"{iid}: {type(ex).__name__}: {ex}")
    if fails:
        print("XATOLAR:\n" + "\n".join(fails))
        sys.exit(1)


# ---------------------------------------------------------------- nashr (Zanjir serveri)
def music_pick(iid):
    d = Path(os.path.expanduser(os.environ.get("VC_MUSIC_DIR", "~/Zanjir-loyiha/music/veritas")))
    tracks = sorted(d.glob("*.mp3"))
    if not tracks:
        raise RuntimeError(f"Musiqa topilmadi: {d}")
    tr = tracks[int(hashlib.md5(iid.encode()).hexdigest(), 16) % len(tracks)]
    cred = {}
    try:
        cred = json.loads((d / "credits.json").read_text(encoding="utf-8")).get(tr.name, {})
    except Exception:
        pass
    title = tr.stem.replace("-", " ").title()
    return tr, f"{title} by {cred.get('author', 'unknown')} (CC0, OpenGameArt)"


def jload(p, default):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return default


def jsave(p, obj):
    p = Path(p)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def disable_old_veritas():
    p = Path(os.path.expanduser("~/Zanjir-loyiha/data/bot_controls.json"))
    c = jload(p, {})
    c["veritas_youtube_enabled"] = False
    jsave(p, c)


def cmd_publish(a):
    import requests
    import telegram as tg
    import render_page as rp
    now = dt.datetime.strptime(a.at, "%Y-%m-%d %H:%M").replace(tzinfo=TZ) if a.at else dt.datetime.now(TZ)
    cur = [(at, iid) for at, iid in slots(now - dt.timedelta(minutes=50), now + dt.timedelta(minutes=50))]
    if not cur:
        print(f"{now:%Y-%m-%d %H:%M}: slot yo'q"); return
    at, iid = min(cur, key=lambda s: abs((s[0] - now).total_seconds()))
    STATE.mkdir(parents=True, exist_ok=True)
    pub, cfg = jload(STATE / "tpl_published.json", {}), jload(STATE / "tpl_config.json", {"youtube": False, "streak": 0})
    if iid in pub and not a.dry:
        print(f"{iid} allaqachon nashr qilingan"); return
    cache = STATE / "tpl_cache"
    cache.mkdir(exist_ok=True)
    print(f"Slot {at:%Y-%m-%d %H:%M} → {iid}")
    try:
        files = {}
        for name in (f"{iid}.json", f"{iid}_uz.mp4", f"{iid}_en.mp4"):
            r = requests.get(asset_url(name), timeout=(30, 600))
            if r.status_code != 200:
                raise RuntimeError(f"Release'da yo'q: {name} ({r.status_code}) — render ulgurmagan")
            (cache / name).write_bytes(r.content)
            files[name] = cache / name
        meta = json.loads(files[f"{iid}.json"].read_text(encoding="utf-8"))
        track, credit = music_pick(iid)
        final = {}
        for lang in ("uz", "en"):
            final[lang] = cache / f"{iid}_{lang}_m.mp4"
            rp.mux(str(files[f"{iid}_{lang}.mp4"]), str(track), str(final[lang]), float(meta["dur"]), fade_out=2.0)
        desc = f"{meta['desc_en']}\nMusic: {credit}\n\n{meta['hashtags']}"
        if a.dry:
            print("DRY:", meta["title_en"], "\n", desc, "\n---\n", meta["caption_uz"]); return
        yt_id, yt_err = None, None
        if cfg.get("youtube"):
            import youtube as yt
            try:
                tok = yt.access_token()
                yt_id = yt.upload(tok, str(final["en"]), meta["title_en"], desc, meta["tags"], short=True)
                yt.comment(tok, yt_id, meta["comment"])
            except Exception as ex:
                yt_err = str(ex)[:300]
        tg.send_video(str(final["uz"]), f"🇺🇿 Koinot sari · {at:%d.%m %H:%M}\n\n{meta['caption_uz']}"[:1024])
        en_cap = f"🇬🇧 Veritas Cosmica · {at:%d.%m %H:%M}\n\n{meta['title_en']}\n\n" + (
            f"✅ YouTube: https://youtube.com/shorts/{yt_id}" if yt_id else
            f"⛔ YouTube xato: {yt_err}" if yt_err else "ℹ️ YouTube hali yoqilmagan (sinov davri)")
        tg.send_video(str(final["en"]), en_cap[:1024])
        pub[iid] = {"at": at.isoformat(), "yt": yt_id, "yt_err": yt_err, "sent": dt.datetime.now(TZ).isoformat()}
        jsave(STATE / "tpl_published.json", pub)
        cfg["streak"] = cfg.get("streak", 0) + 1 if not yt_err else 0
        if not cfg.get("youtube") and cfg["streak"] >= PROMOTE_AFTER and not cfg.get("no_auto"):
            cfg["youtube"] = True
            disable_old_veritas()
            tg.message(f"✅ Shablon videolar {PROMOTE_AFTER} slot ketma-ket xatosiz keldi.\n"
                       "Endi inglizcha versiyalar @veritascosmica YouTube'ga ham yuklanadi (05:00 / 22:30),\n"
                       "eski Koinot→Veritas qayta joylash navbati o'chirildi (veritas_youtube_enabled=false).")
        for name in list(files) + [final["uz"].name, final["en"].name]:
            (cache / name).unlink(missing_ok=True)
    except Exception as ex:
        cfg["streak"] = 0
        print("XATO:", ex)
        if not a.dry:
            try:
                tg.message(f"⛔ Shablon video ({at:%d.%m %H:%M}, {iid}) yuborilmadi: {str(ex)[:500]}")
            except Exception:
                pass
    finally:
        if not a.dry:
            jsave(STATE / "tpl_config.json", cfg)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("plan"); p.add_argument("n", nargs="?", type=int, default=14)
    p = sp.add_parser("render"); p.add_argument("id"); p.add_argument("--gpu", action="store_true"); p.add_argument("--out", default="build/tpl")
    p.add_argument("--fps", type=int, default=30); p.add_argument("--lang", default="uz,en")
    p = sp.add_parser("build"); p.add_argument("--ahead", type=float, default=2); p.add_argument("--max", type=int, default=6)
    p.add_argument("--gpu", action="store_true"); p.add_argument("--upload", action="store_true")
    p = sp.add_parser("todo"); p.add_argument("--ahead", type=float, default=2); p.add_argument("--max", type=int, default=6)
    p = sp.add_parser("publish"); p.add_argument("--at"); p.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    if a.cmd == "plan":
        now = dt.datetime.now(TZ)
        for at, iid in slots(now, now + dt.timedelta(days=a.n / 2 + 1))[:a.n]:
            print(f"{at:%a %Y-%m-%d %H:%M}  {iid}")
        n_left = len(bank()) - sum(1 for _, i in slots(dt.datetime(2000, 1, 1, tzinfo=TZ), now) if not i.startswith("ast-"))
        print(f"Bankda ishlatilmagan ssenariy: {max(n_left, 0)}")
    elif a.cmd == "render":
        for f in render(a.id, ROOT / a.out, cpu=not a.gpu, fps=a.fps, langs=a.lang.split(",")):
            print("TAYYOR", f)
    elif a.cmd == "todo":
        print(json.dumps({"id": todo_list(a.ahead, a.max) or ["none"]}))
    elif a.cmd == "build":
        cmd_build(a)
    elif a.cmd == "publish":
        cmd_publish(a)


if __name__ == "__main__":
    main()
