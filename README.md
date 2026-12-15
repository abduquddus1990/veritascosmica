# Veritas Cosmica

English space documentaries and Shorts, rendered entirely from code (three.js + Playwright + ffmpeg).

- `data/<episode>.json` — script (sections with narration text and scene notes)
- `.github/workflows/voice.yml` — free Edge TTS narration, subtitles and word timings → `output/long/<episode>/`
- `tools/narrate.py` — narration builder

## Credits
- Planet textures (Jupiter, Mars, Moon, Milky Way): [Solar System Scope](https://www.solarsystemscope.com/textures/), CC BY 4.0
- Earth: NASA Blue Marble (public domain)
- Engine: three.js (MIT) — bloom, lens flare, custom shaders
