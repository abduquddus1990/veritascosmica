# episode.json sxemasi

Joyi: `studio/episodes/<YYYY-MM-DD>-<format>-<qisqa-nom>/episode.json`
Slug papka nomi bilan bir xil. `_` bilan boshlangan papkalar — sinov (botga yuborilmaydi).

```jsonc
{
  "format": "short",                 // "short" (1080×1920) | "long" (1920×1080)
  "resolution": "1080p",             // "1080p" | "4k" (uzun videoda 4K manbalar bo'lsa)
  "publish_on": "2026-12-21",        // shu kuni 04:30 da render → bot
  "slot": "07:00",                   // sen YouTube'ga yuklaydigan vaqt (eslatma)
  "series": "2026-12-21-long-iron-rain",  // qaysi uzun videoga tegishli
  "format_type": "Number",           // Number | Myth vs Reality | New Discovery | History Moment | Scale Shock
  "voice": "en-US-AndrewMultilingualNeural", "rate": "+7%", "pitch": "-2Hz",
  "mood": "awe",                     // awe | tension | wonder  (protsedurali musiqa palitrasi)
  "hook_text": "IT RAINS IRON",      // 2–5 so'z, birinchi 3 s ekranda
  "synthetic": false,                // fotorealistik CGI bo'lsa true
  "sections": [
    {
      "id": "hook",
      "text": "On this planet, it rains molten iron every night.",
      "emph": ["iron"],
      "chapter": "",                 // faqat uzun video: bob nomi (tavsifdagi vaqtlar ham shundan)
      "callouts": [ {"text": "2,400 °C", "word": "molten", "sub": "dayside temperature", "dur": 2.4, "offset": 0} ],
      "shots": [
        {"src": "esawebb:weic2xxxa", "kind": "video", "credit": "ESA/Webb, NASA & CSA, …", "in": 2.0, "speed": 0.8, "cx": 0.5},
        {"src": "nasa:PIA12345", "kind": "image", "move": "push_fast", "focus": [0.62, 0.41], "label": "Artist's impression"},
        {"src": "svs:5123", "kind": "video", "frame": "fit", "w": 2},
        {"kind": "card", "seed": 3}   // yulduzli fon — callout uchun toza fon
      ]
    }
  ],
  "cta": true,
  "captions": true,
  "music": "",                       // ixtiyoriy: litsenziyali trek yo'li (bo'sh = o'z musiqamiz)
  "meta": {
    "titles": ["…", "…", "…"],
    "description": "1-qator va'da…",
    "tags": ["space", "…"],
    "pinned_comment": "…",
    "instagram": "…",
    "sources": ["https://…", "https://…"],
    "credits": []
  },
  "shorts": ["slug-1", "slug-2"]     // faqat uzun video: undan yasalgan shortslar
}
```

## shots — vaqt taqsimoti
Bo'lim vaqti (diktor) shotlarga `w` (og'irlik, standart 1) bo'yicha bo'linadi, kesimlar eng yaqin so'z boshiga yopishadi.
Aniq uzunlik kerak bo'lsa `"dur": 2.0`.

## src manbalari
| Prefiks | Manba | Litsenziya | ID qayerdan |
|---|---|---|---|
| `nasa:` | images.nasa.gov | Public domain (NASA) | sahifa URL'idagi nasa_id (masalan `PIA23122`, `jsc2023e012345`) |
| `svs:` | svs.gsfc.nasa.gov | Public domain | `svs.gsfc.nasa.gov/5123/` → `5123` |
| `esawebb:` | esawebb.org | CC BY 4.0 | `esawebb.org/images/weic2216a/` → `weic2216a` (video: `/videos/weic2216b/`) |
| `esahubble:` | esahubble.org | CC BY 4.0 | `heic…`, `potw…` |
| `eso:` | eso.org | CC BY 4.0 | `eso1907a` |
| `url:` | to'g'ridan-to'g'ri | o'zing tekshir | |
| `local:` | repo fayli | — | `local:solar/assets/sun.jpg`, `local:renders/x.mp4` |

ESA/Webb, ESA/Hubble va ESO kadrlarida `credit` sahifadagi matn bilan AYNAN bir xil bo'lsin.
esa.int (asosiy ESA sayti) kadrlarini ISHLATMA — tijoriy (monetizatsiyali) foydalanish uchun alohida ruxsat talab qiladi.
