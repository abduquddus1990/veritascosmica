"""Epizodni to'liq yig'ish: ovoz -> kadrlar -> montaj -> grafika -> miks -> yakuniy mp4 + muqova + meta.md + QA.

  python studio/pipeline/render.py <slug|episode.json> [--narration-from output/long/<nom>] [--preview]

--narration-from : tayyor narration.mp3 + timeline.json (eski voice.yml natijasi) bilan sinash
--preview        : yarim o'lcham, tez sinov (kompozitsiya/vaqtni tekshirish uchun)
"""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from common import load_episode, size_of, ff, probe, BUILD, FONTS, PRESET
import fetch, visuals, captions, music, qa, meta

TAIL = {"short": 1.6, "long": 6.0}


def snap(t, words, tol=0.35):
    """Kesimni eng yaqin so'z boshiga yopishtiramiz — montaj nutq ritmiga tushadi."""
    best = min(words, key=lambda w: abs(w["s"] - t), default=None)
    return best["s"] - 0.04 if best and abs(best["s"] - t) <= tol else t


def plan_shots(ep, tl):
    secs = tl["sections"]
    total = tl["duration"] + TAIL[ep["format"]]
    words = [w for s in secs for w in s["words"]]
    shots = []
    for i, (sec, src) in enumerate(zip(secs, ep["sections"])):
        a = 0.0 if i == 0 else secs[i]["start"] - 0.12
        b = (secs[i + 1]["start"] - 0.12) if i + 1 < len(secs) else total
        lst = src.get("shots") or [{"kind": "card"}]
        fixed = sum(s.get("dur", 0) for s in lst)
        flex = [s for s in lst if "dur" not in s]
        wsum = sum(s.get("w", 1) for s in flex) or 1
        t = a
        for k, s in enumerate(lst):
            d = s.get("dur") or max(0.6, (b - a - fixed) * s.get("w", 1) / wsum)
            end = b if k == len(lst) - 1 else snap(t + d, words)
            shots.append({**s, "t0": round(t, 3), "dur": round(end - t, 3), "section": sec["id"]})
            t = end
    # kadr bo'shliqlarini yo'qotish uchun davomiyliklarni kadr tiniga yaxlitlaymiz
    acc = 0.0
    for s in shots:
        s["t0"] = round(acc, 3)
        s["dur"] = round(round(s["dur"] * 30) / 30, 3)
        acc += s["dur"]
    return shots


def render(ep, narration_from=None, preview=False):
    W, H = size_of(ep)
    if preview:
        W, H = W // 2, H // 2
    out = BUILD / ep["slug"]
    out.mkdir(parents=True, exist_ok=True)
    clips = out / "clips"
    clips.mkdir(exist_ok=True)
    # 1. ovoz
    if narration_from:
        src = Path(narration_from)
        ff("-i", src / "narration.mp3", "-ar", 44100, "-ac", 1, out / "narration.wav")
        tl = json.loads((src / "timeline.json").read_text())
        tl.setdefault("duration", tl["sections"][-1]["end"])
    else:
        import tts
        tl = tts.narrate(ep)
    if len(tl["sections"]) != len(ep["sections"]):
        raise SystemExit("timeline va episode bo'limlari soni mos emas")
    # 2. shotlar
    shots = plan_shots(ep, tl)
    res = ep["resolution"]
    lst = []
    for i, s in enumerate(shots):
        if s.get("kind") == "card" and "src" not in s:
            path, kind, credit = None, "card", ""
        else:
            try:
                path, kind, credit = fetch.resolve(s, res)
            except LookupError as e:          # manba topilmasa — yulduzli kartochka, render to'xtamaydi
                print(f"  ⚠️ {e} -> card", flush=True)
                path, kind, credit = None, "card", ""
        s["credit"] = s.get("credit") or credit
        key = hashlib.sha1(json.dumps([str(path), kind, W, H, {k: v for k, v in s.items() if k not in ("t0", "section", "credit")}],
                                      sort_keys=True).encode()).hexdigest()[:12]
        clip = clips / f"{i:03d}_{key}.mp4"
        if not clip.exists():
            print(f"  shot {i+1}/{len(shots)} {s.get('src','card')} {s['dur']:.2f}s", flush=True)
            visuals.make_shot(s, path, kind, clip, W, H, clips)
        lst.append(clip)
    cl = out / "concat.txt"
    cl.write_text("".join(f"file '{p.resolve()}'\n" for p in lst))
    raw = out / "video_raw.mp4"
    ff("-f", "concat", "-safe", 0, "-i", cl, "-c", "copy", raw)
    # 3. grafika + 4. audio
    ass = captions.build(ep, tl, shots, W, H, out / "graphics.ass")
    mixed = music.mix(ep, tl, out / "narration.wav", out / "mix.wav", out)
    total = tl["duration"] + TAIL[ep["format"]]
    final = out / f"{ep['slug']}{'_preview' if preview else ''}.mp4"
    grade = ep.get("grade", "eq=contrast=1.06:saturation=1.08,vignette=PI/5")
    grain = "" if preview else ",noise=alls=3:allf=t"
    vf = f"{grade}{grain},ass={ass}:fontsdir={FONTS}"
    br = ["-crf", "19"] if not preview else ["-crf", "26"]
    ff("-i", raw, "-i", mixed, "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a",
       "-c:v", "libx264", "-preset", "veryfast" if preview else PRESET, *br, "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", final)
    # 5. muqova (hook kadrdan) + meta + QA
    ff("-ss", 0.9, "-i", final, "-frames:v", 1, "-q:v", 2, out / "cover.jpg")
    (out / "shots.json").write_text(json.dumps(shots, indent=1, ensure_ascii=False))
    meta.write(ep, tl, shots, out / "meta.md")
    report = qa.check(ep, tl, shots, final, W, H)
    (out / "qa.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return final, report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--narration-from")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    f, r = render(load_episode(a.episode), a.narration_from, a.preview)
    print("TAYYOR:", f, probe(f))
    sys.exit(0 if r["ok"] else 2)
