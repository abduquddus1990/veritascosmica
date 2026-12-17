# Epizod fayllari

Papka: `episodes/<YYYY-MM-DD>-<nom>/` — sana = **uzun video botga yuboriladigan kun** (dushanba yoki payshanba).
Fayllar: `<seriya>__long.json`, `<seriya>__s1.json` … (dushanba epizodi: 3 short, payshanba: 4 short), ixtiyoriy `scenes.js`, oxirida bo'sh `READY`.
Shortslar uzun video kunidan boshlab har kuni bittadan yuboriladi.

```jsonc
{
  "series": "2026-12-21-saturn", "part": "long",       // long | s1 | s2 ...
  "format": "long",                                    // long (1920×1080) | short (1080×1920)
  "hook_text": "Saturn would float in water",          // birinchi ~3 s ekranda (2–6 so'z)
  "mood": "awe",                                       // awe | tension | wonder (musiqa)
  "voice": "en-US-AndrewMultilingualNeural", "rate": "+2%", "pitch": "-2Hz",   // short: "+6%"
  "pause": 0.45,                                       // short: 0.3
  "sections": [
    {"id": "c0a", "scene": "jup_reveal", "text": "…", "chapter": "", "pause": 1.2,
     "emph": ["water"],                                // shortlarda subtitrda aksent
     "callouts": [{"text": "0.69 g/cm³", "word": "density", "sub": "less dense than water", "dur": 2.4}]}
  ],
  "meta": {"titles": ["…","…","…"], "description": "…", "tags": ["…"], "pinned_comment": "…", "sources": ["https://…", "https://…"]}
}
```
- `scene` — `docs/SCENES.md` dagi nom yoki `scenes.js` da qo'shilgan yangi nom.
- `chapter` — uzun videoda bob boshlanadigan bo'limda (tavsifdagi vaqtlar avtomatik).
- `callouts[].word` — shu so'z aytilganda chiqadi (raqam bo'lsa ssenariydagi yozilishi bilan, masalan "50,000").
- Uzun: 550–900 so'z (~4–6 daq), 6 bob, bo'limlar 1–2 jumla. Short: 45–110 so'z, `hook`/`m1..m3`/`end`.
- Tekshiruv: `python tools/series.py validate <seriya>`.
