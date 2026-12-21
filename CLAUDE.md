# Veritas Cosmica — Claude uchun ko'rsatma

YouTube @veritascosmica (ingliz tili). Egasi bilan muloqot: o'zbekcha, "sen". Egasi avval taklif, keyin kod kutadi.

## Tizim (to'liq avtomatik)
```
Claude rejalashtirilgan sessiya (yak 21:37, chor 21:37 Toshkent)
  └─ docs/WEEKLY_PROMPT.md bo'yicha: mavzu → ssenariy (1 uzun + 4 short) → kerak bo'lsa yangi 3D sahnalar → sinov kadrlar → push + READY
GitHub Actions: produce.yml  (READY push qilinganda)
  └─ Edge TTS ovoz → 3D render (17+ server parallel, solar/space.html) → grafika+musiqa (tools/assemble3d.py) → Release ep-<seriya> → state/queue.json
Zanjir serveri cron'i (deploy/vps_publish.sh; GitHub cron soatlab kechikkani uchun)  (Toshkent: har kuni 21:00, yakshanba 00:00)
  └─ tools/publish.py: uzun video dush/pay 21:00 · short har kuni 21:00 · 8-short yak 00:00
     → @veritascosmica YouTube (publishAt bilan aniq vaqtda) + @YoutubeZanjirBot (video + meta.md + YouTube havola)
GitHub Actions: templates.yml  (har 6 soatda; AI'siz shablon shortslar)
  └─ tools/tpl.py: jadvaldagi keyingi 2 kun slotlaridan Release 'tpl' da yo'qlarini render (planet/index.html — 10 jism, to'liq protsedurali; asteroid/index.html — JPL CNEOS)
Zanjir serveri cron'i (deploy/vps_tpl.sh)  (Toshkent: har kuni 05:00 va 22:30; zaxira 05:20/22:50)
  └─ tools/tpl.py publish: CC0 musiqa qo'shadi → bot (uz: Koinot sari + en) → @veritascosmica YouTube (en; sinov davridan keyin)
     Jadval: dushanba 22:30 — "Asteroid shu hafta", qolgani templates/bank/facts.json tartibida. Holat: ~/veritas_state/tpl_*.json
     6 slot xatosiz → YouTube o'zi yoqiladi. Eski Koinot→Veritas navbati butunlay o'chiq (vps_tpl.sh har safar veritas_youtube_enabled=false qo'yadi).
```

## Fayllar
| Yo'l | Vazifa |
|---|---|
| `solar/space.html` | umumiy 3D dvigatel (three.js, CPU/swiftshader, deterministik `window.render(t)`) — 17 tayyor sahna |
| `episodes/<YYYY-MM-DD>-<nom>/<seriya>__long.json`, `__s1.json`… | ssenariy + sahna nomlari + grafika + meta (sxema: `docs/SCHEMA.md`) |
| `episodes/<seriya>/scenes.js` | ixtiyoriy: shu epizodga yangi sahnalar (`docs/SCENES.md`) |
| `episodes/<seriya>/READY` | bo'sh fayl — ishlab chiqarishni boshlaydi |
| `tools/narrate.py` · `render3d.py` · `assemble3d.py` · `series.py` · `publish.py` · `yt_auth.py` | ovoz · render · montaj · reja/navbat/tekshiruv · jadval bo'yicha nashr · YouTube token (bir marta) |
| `engine/py/` | captions (ASS grafika), music (protsedurali musiqa + ducking), telegram, youtube |
| `templates/planet/index.html` · `templates/asteroid/index.html` · `templates/bank/facts.json` · `tools/tpl.py` | shablon shortslar: dvigatel · asteroid · ssenariy banki (faqat oxiriga qo'shiladi) · reja/render/nashr |
| `docs/STORY_BIBLE.md` · `docs/LESSONS.md` · `docs/topics.json` | ssenariy qoidalari · saboqlar · ishlatilgan mavzular |

## Lokal buyruqlar (VS Code terminali)
```bash
pip install -r requirements.txt playwright && python -m playwright install chromium   # + ffmpeg
python tools/series.py validate 2026-12-16-jupiter
python tools/series.py plan 2026-12-16-jupiter
# bitta sahnani ko'rish: python -m http.server → http://localhost:8000/solar/space.html?scene=grs_close&u=.8
python tools/render3d.py 2026-12-16-jupiter__s1 1080 1920 0 1 raw.mp4     # ovoz (output/long/<stem>) bo'lishi kerak
python tools/assemble3d.py 2026-12-16-jupiter__s1 raw.mp4 build/
python tools/publish.py --plan 14        # keyingi 2 haftalik nashr jadvali
```

## Qat'iy qoidalar
- Ovoz va ekrandagi matn — INGLIZCHA. Faktlar 2 manba bilan; gipoteza "hypothesis" deb aytiladi.
- Vizual: NASA'ning ochiq (public domain) kadrlari ruxsat, lekin har videoning umumiy davomiyligidan ko'pi bilan 20%; qolgan ≥80% — o'z 3D kodimiz. Faqat NASA manbalari (nasa.gov, science.nasa.gov, svs.gsfc.nasa.gov, images.nasa.gov); ESA/ESO va boshqalarning kadrlari yo'q. NASA logotipi ishlatilmaydi, "NASA tasdiqlagan" degan taassurot berilmaydi; tavsifga "Footage: NASA" krediti yoziladi. Hozircha dvigatel klip qo'shishni qo'llamaydi — egasi texnik yechimni tasdiqlaguncha hamma kadr 3D.
- Avtomatik nashr faqat `tools/publish.py` va `tools/tpl.py publish` (server cron'i) orqali: @veritascosmica YouTube + bot, belgilangan jadvalda. Boshqa platformaga avtomatik joylanmaydi; sessiya o'zi hech narsa yuklamaydi.
- Sirlar faqat GitHub Secrets'da (TG_BOT_TOKEN, TG_ADMIN_CHAT_ID) va Zanjir serverida (config.json, veritas_youtube_token.pickle). Nashr holati serverda: ~/veritas_state/. Repoga token yozilmaydi.
- Egasining har yangi talabi/tanqidi `docs/LESSONS.md` ga yoziladi.
