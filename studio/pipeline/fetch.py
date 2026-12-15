"""Haqiqiy kosmik kadrlar va rasmlarni bepul, litsenziyasi ochiq manbalardan yuklab olish.

src formati (episode.json -> shots[].src):
  nasa:<nasa_id>        images.nasa.gov (NASA — public domain; NASA logotipi ishlatilmaydi)
  svs:<id>              NASA Scientific Visualization Studio (ko'pchiligi 4K, public domain)
  esawebb:<id>          esawebb.org  (CC BY 4.0 — kredit majburiy)  masalan weic2205a
  esahubble:<id>        esahubble.org (CC BY 4.0)                   masalan heic1509a
  eso:<id>              eso.org       (CC BY 4.0)                   masalan eso1907a
  url:<https://...>     to'g'ridan-to'g'ri fayl (litsenziyasini o'zing tekshir)
  local:<repo/yo'l>     repodagi fayl (masalan three.js render, solar/assets/*.jpg)

kind: "video" yoki "image" (djangoplicity manbalari uchun majburiy, qolganlarida kengaytmadan aniqlanadi).
"""
import hashlib, json, re, sys
from pathlib import Path
import requests
from common import CACHE, REPO

UA = {"User-Agent": "VeritasCosmicaStudio/1.0 (educational; github.com/abduquddus1990/veritascosmica)"}
CREDIT = {"nasa": "NASA", "svs": "NASA's Scientific Visualization Studio", "esawebb": "ESA/Webb",
          "esahubble": "ESA/Hubble", "eso": "ESO", "url": "", "local": ""}
DJANGO = {  # sayt -> (video bazasi, rasm bazasi)
    "esawebb": ("https://cdn.esawebb.org/archives/videos/{fmt}/{id}.mp4", "https://cdn.esawebb.org/archives/images/{fmt}/{id}.jpg"),
    "esahubble": ("https://cdn.esahubble.org/archives/videos/{fmt}/{id}.mp4", "https://cdn.esahubble.org/archives/images/{fmt}/{id}.jpg"),
    "eso": ("https://cdn.eso.org/videos/{fmt}/{id}.mp4", "https://cdn.eso.org/images/{fmt}/{id}.jpg"),
}
VIDEO_FMTS = {"4k": ["ultra_hd", "hd_1080p25_screen"], "1080p": ["hd_1080p25_screen", "ultra_hd"]}
IMAGE_FMTS = ["large", "publicationjpg", "screen"]


def _ok(url):
    try:
        r = requests.head(url, headers=UA, timeout=30, allow_redirects=True)
        if r.status_code == 405:                     # HEAD ruxsat etilmasa GET bilan
            r = requests.get(url, headers=UA, timeout=30, stream=True)
            r.close()
        return r.status_code == 200 and int(r.headers.get("content-length", 100_000)) > 10_000
    except requests.RequestException:
        return False


def _nasa_search(query, kind, pick=0):
    """images.nasa.gov qidiruvi — aniq ID bilmasak ham mos kadr topiladi."""
    r = requests.get("https://images-api.nasa.gov/search", params={"q": query, "media_type": kind}, headers=UA, timeout=60)
    items = r.json()["collection"]["items"]
    if len(items) <= pick:
        raise LookupError(f"nasa_search:{query} — natija yo'q")
    d = items[pick]["data"][0]
    print(f"    nasa_search '{query}' -> {d['nasa_id']} | {d.get('title','')[:70]}", flush=True)
    return d["nasa_id"]


def _download(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, headers=UA, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.rename(dest)
    return dest


def _nasa(aid, kind, res):
    hrefs = [i["href"] for i in requests.get(f"https://images-api.nasa.gov/asset/{aid}", headers=UA, timeout=60).json()["collection"]["items"]]
    if kind == "video":
        order = ["~orig.mp4", "~large.mp4", "~medium.mp4"] if res == "4k" else ["~large.mp4", "~orig.mp4", "~medium.mp4"]
    else:
        order = ["~orig.jpg", "~orig.png", "~orig.tif", "~large.jpg", "~medium.jpg"]
    for suf in order:
        for h in hrefs:
            if h.endswith(suf):
                return h.replace("http://", "https://")
    raise LookupError(f"nasa:{aid} — mos {kind} topilmadi")


def _svs(sid, kind, res):
    data = requests.get(f"https://svs.gsfc.nasa.gov/api/{sid}", headers=UA, timeout=60).json()
    cands = []

    def walk(o):
        if isinstance(o, dict):
            url, w = o.get("url", ""), o.get("width") or 0
            bad = ("subtitle", "_print", "searchweb", "_thm", "caption")
            if isinstance(url, str) and w and not any(b in url.lower() for b in bad):
                if kind == "video" and url.lower().endswith((".mp4", ".m4v", ".webm")):
                    cands.append((w, url))
                if kind == "image" and url.lower().endswith((".jpg", ".png", ".tif")) and "_thm" not in url and "searchweb" not in url:
                    cands.append((w, url))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(data)
    if not cands:
        raise LookupError(f"svs:{sid} — {kind} topilmadi")
    cap = 3840 if res == "4k" else 1920
    good = [c for c in cands if c[0] <= cap and c[0] >= cap * 0.5 and c[1].lower().endswith((".mp4", ".m4v") if kind == "video" else (".jpg", ".png", ".tif"))]
    pick = max(good or cands, key=lambda c: c[0] if c[0] <= cap * 2 else -c[0])
    return pick[1].replace("http://", "https://")


def _django(site, aid, kind, res, fmt=None):
    vbase, ibase = DJANGO[site]
    fmts = [fmt] if fmt else (VIDEO_FMTS[res] if kind == "video" else IMAGE_FMTS)
    for f in fmts:
        u = (vbase if kind == "video" else ibase).format(fmt=f, id=aid)
        if _ok(u):
            return u
    raise LookupError(f"{site}:{aid} — {kind} ({', '.join(fmts)}) topilmadi")


def resolve(shot, res="1080p"):
    """shot -> (local Path, kind, credit). src ro'yxat bo'lsa — birinchi ishlagani olinadi (zaxira manbalar)."""
    if isinstance(shot["src"], list):
        err = None
        for s in shot["src"]:
            try:
                return resolve({**shot, "src": s}, res)
            except Exception as e:
                err = e
                print(f"    zaxira: {s} ishlamadi ({e})", flush=True)
        raise LookupError(f"Hech bir manba ishlamadi: {shot['src']} ({err})")
    src = shot["src"]
    prov, _, ident = src.partition(":")
    if prov == "nasa_search":
        ident = _nasa_search(ident, shot.get("kind", "image"), shot.get("pick", 0))
        prov, src = "nasa", f"nasa:{ident}"
    if prov not in CREDIT:
        raise ValueError(f"Noma'lum manba: {src}")
    if prov == "local":
        p = (REPO / ident).resolve()
        kind = shot.get("kind") or ("video" if p.suffix.lower() in (".mp4", ".mov", ".webm") else "image")
        return p, kind, shot.get("credit", "")
    kind = shot.get("kind")
    if prov == "url":
        url = ident
        kind = kind or ("video" if re.search(r"\.(mp4|mov|webm)(\?|$)", url, re.I) else "image")
    else:
        kind = kind or ("image" if prov in DJANGO else "video")
        url = {"nasa": lambda: _nasa(ident, kind, res), "svs": lambda: _svs(ident, kind, res)}.get(
            prov, lambda: _django(prov, ident, kind, res, shot.get("fmt")))()
    ext = Path(url.split("?")[0]).suffix.lower() or (".mp4" if kind == "video" else ".jpg")
    dest = CACHE / prov / (hashlib.sha1(url.encode()).hexdigest()[:16] + ext)
    _download(url, dest)
    credit = shot.get("credit") or CREDIT[prov]
    (dest.parent / (dest.name + ".json")).write_text(json.dumps({"src": src, "url": url, "credit": credit}))
    return dest, kind, credit


if __name__ == "__main__":
    for s in sys.argv[1:]:
        print(resolve({"src": s}))
