"""Avtomatik sifat nazorati — har render oxirida. Xato bo'lsa botga yuborilmaydi (yoki ogohlantirish bilan)."""
import re, subprocess
from common import probe


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    return float(m[-1]) if m else None


def check(ep, tl, shots, path, W, H):
    p = probe(path)
    short = ep["format"] == "short"
    errs, warns = [], []
    if (p["w"], p["h"]) != (W, H):
        errs.append(f"o'lcham {p['w']}x{p['h']} != {W}x{H}")
    if short and p["dur"] > 180:
        errs.append(f"Shorts 3 daqiqadan uzun: {p['dur']:.1f}s")
    if short and not (12 <= p["dur"] <= 75):
        warns.append(f"Shorts davomiyligi {p['dur']:.1f}s (tavsiya 20–50s)")
    first = tl["sections"][0]
    first_word = first["words"][0]["s"] if first["words"] else 9
    if first_word > 0.6:
        errs.append(f"birinchi so'z {first_word:.2f}s da — hook kechikmoqda (<0.6s bo'lsin)")
    if short and first["end"] > 4.0:
        warns.append(f"hook jumlasi {first['end']:.1f}s — 3.5s dan qisqa qilish tavsiya")
    if short and not ep.get("hook_text"):
        warns.append("hook_text yo'q — birinchi kadrda katta matn bo'lmaydi")
    long_shots = [s for s in shots if s["dur"] > (4.5 if short else 9)]
    if long_shots:
        warns.append(f"{len(long_shots)} ta shot juda uzun (Shorts: ≤4.5s, uzun: ≤9s) — vizual yangilanish sustlashadi")
    if not shots or shots[0].get("kind") == "card":
        warns.append("birinchi kadr 'card' — eng kuchli haqiqiy kadr bilan boshlash kerak")
    first_src = lambda s: (s.get("src") if isinstance(s.get("src"), str) else (s.get("src") or [""])[0]) or ""
    missing = [first_src(s) for s in shots if first_src(s).split(":")[0] in ("esawebb", "esahubble", "eso") and not s.get("credit")]
    if missing:
        errs.append(f"CC BY kadrlar kreditsiz: {missing}")
    words = sum(len(s["words"]) for s in tl["sections"])
    wpm = words / max(1, tl["duration"]) * 60
    if not (130 <= wpm <= 200):
        warns.append(f"nutq tezligi {wpm:.0f} so'z/daq (tavsiya 150–185)")
    lufs = loudness(path)
    target = -13 if short else -14
    if lufs is None or abs(lufs - target) > 1.5:
        warns.append(f"loudness {lufs} LUFS (maqsad {target})")
    return {"ok": not errs, "errors": errs, "warnings": warns, "duration": round(p["dur"], 2),
            "size": f"{p['w']}x{p['h']}", "lufs": lufs, "wpm": round(wpm), "shots": len(shots)}
