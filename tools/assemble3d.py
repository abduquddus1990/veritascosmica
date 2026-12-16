"""3D render + ovoz + grafika + musiqa → yakuniy video.
  python tools/assemble3d.py <ep> <long|short> <raw.mp4> <out.mp4>
Grafika spetsifikatsiyasi: render/specs/<ep>.json  {"hook_text":..., "callouts":{"<section_id>":[{text,word,sub,dur}]}, "chapters":true}
"""
import json, sys, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "studio" / "pipeline"))
import captions, music                                     # noqa: E402
from common import FONTS, ff, probe                          # noqa: E402

ep_name, fmt, raw, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
data = json.loads((ROOT / "data" / f"{ep_name}.json").read_text())
tl = json.loads((ROOT / "output" / "long" / ep_name / "timeline.json").read_text())
spec = json.loads((ROOT / "render" / "specs" / f"{ep_name}.json").read_text())
tl["duration"] = tl["sections"][-1]["end"]
work = out.parent / f"_{ep_name}"
work.mkdir(parents=True, exist_ok=True)
secs = []
for s in data["sections"]:
    secs.append({"id": s["id"], "text": s["text"], "chapter": s.get("chapter", ""),
                 "callouts": spec.get("callouts", {}).get(s["id"], []), "emph": spec.get("emph", {}).get(s["id"], [])})
ep = {"slug": ep_name, "format": fmt, "sections": secs, "hook_text": spec.get("hook_text", ""),
      "captions": fmt == "short", "cta": True, "mood": spec.get("mood", "awe")}
info = probe(raw)
W, H = info["w"], info["h"]
ass = captions.build(ep, tl, [], W, H, work / "g.ass")
narr = work / "narration.wav"
ff("-i", ROOT / "output" / "long" / ep_name / "narration.mp3", "-ar", 44100, "-ac", 1, narr)
mix = music.mix(ep, tl, narr, work / "mix.wav", work)
total = min(info["dur"], tl["duration"] + (1.6 if fmt == "short" else 5.0))
ff("-i", raw, "-i", mix, "-filter_complex", f"[0:v]eq=contrast=1.04:saturation=1.06,noise=alls=2:allf=t,ass={ass}:fontsdir={FONTS}[v]",
   "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
   "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", out)
ff("-ss", 1.2, "-i", out, "-frames:v", 1, "-q:v", 2, out.with_suffix(".jpg"))
print("TAYYOR", out, probe(out))
