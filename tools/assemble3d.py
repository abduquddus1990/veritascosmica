"""3D render + ovoz + grafika + musiqa → yakuniy video, muqova va meta.md.
  python tools/assemble3d.py <stem> <raw.mp4> <out_dir>
Grafika epizod JSON'ining o'zida: hook_text, mood, sections[].callouts/emph/chapter, meta{titles,description,tags,...}
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "py"))
import captions, music                     # noqa: E402
from util import FONTS, TEXTURE_CREDIT, ff, probe           # noqa: E402

stem, raw, out_dir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
series = stem.split("__")[0]
ep = json.loads((ROOT / "episodes" / series / f"{stem}.json").read_text(encoding="utf-8"))
tl = json.loads((ROOT / "output" / "long" / stem / "timeline.json").read_text(encoding="utf-8"))
tl["duration"] = tl["sections"][-1]["end"]
fmt = ep.get("format", "short")
out_dir.mkdir(parents=True, exist_ok=True)
work = out_dir / f"_work_{stem}"
work.mkdir(exist_ok=True)
G = {"slug": stem, "format": fmt, "hook_text": ep.get("hook_text", ""), "captions": fmt == "short", "cta": True,
     "mood": ep.get("mood", "awe"),
     "sections": [{"id": s["id"], "text": s["text"], "chapter": s.get("chapter", ""), "callouts": s.get("callouts", []),
                   "emph": s.get("emph", [])} for s in ep["sections"]]}
info = probe(raw)
W, H = info["w"], info["h"]
ass = captions.build(G, tl, [], W, H, work / "g.ass")
narr = work / "narration.wav"
ff("-i", ROOT / "output" / "long" / stem / "narration.mp3", "-ar", 44100, "-ac", 1, narr)
mix = music.mix(G, tl, narr, work / "mix.wav", work)
total = min(info["dur"], tl["duration"] + (1.6 if fmt == "short" else 5.0))
out = out_dir / f"{stem}.mp4"
ff("-i", raw, "-i", mix, "-filter_complex",
   f"[0:v]eq=contrast=1.04:saturation=1.06,noise=alls=2:allf=t,ass={ass}:fontsdir={FONTS}[v]",
   "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
   "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", out)
ff("-ss", 1.2, "-i", out, "-frames:v", 1, "-q:v", 2, out_dir / f"{stem}.jpg")

# meta.md — YouTube'ga qo'lda yuklash uchun tayyor matn
m = ep.get("meta", {})
L = [f"# {stem}", "", "## Sarlavha variantlari"] + [f"{i + 1}. {t}" for i, t in enumerate(m.get("titles", []))]
desc = m.get("description", "")
if fmt == "long":
    ch, first = [], True
    for s, src in zip(tl["sections"], ep["sections"]):
        if first or src.get("chapter"):
            t = 0 if first else s["start"]
            ch.append(f"{int(t // 60)}:{int(t % 60):02d} {src.get('chapter') or 'Intro'}")
            first = False
    desc += "\n\nChapters:\n" + "\n".join(ch)
if m.get("sources"):
    desc += "\n\nSources:\n" + "\n".join(f"• {u}" for u in m["sources"])
desc += "\n\nAnimation, narration and music: Veritas Cosmica (original)."
desc += "\n" + TEXTURE_CREDIT
L += ["", "## Tavsif", desc.strip(), "", "## Teglar", ", ".join(m.get("tags", [])), "",
      "## Pinned comment", m.get("pinned_comment", ""), "",
      "## Sozlamalar", f"- {'Shorts 9:16' if fmt == 'short' else 'Uzun video 16:9'} · {total:.0f} s",
      "- Altered or synthetic content: yo'q (ilmiy animatsiya, haqiqiy deb ko'rsatilmaydi)", "- Til: English"]
(out_dir / f"{stem}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("TAYYOR", out, probe(out))
