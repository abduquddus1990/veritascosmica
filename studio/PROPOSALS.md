# Sifatni kuchaytirish — takliflar va yo'l xaritasi (2026-12-15)

## A. Hozir qurilgan (v1)
| Soha | Yechim | Nega |
|---|---|---|
| Haqiqiy kadr | NASA Image Library API, NASA SVS API (4K), ESA/Webb, ESA/Hubble, ESO CDN (ultra_hd 3840×2160) | Bepul, tijoriy foydalanishga ochiq (NASA — public domain; ESA/Webb, ESA/Hubble, ESO — CC BY 4.0 kredit bilan) |
| Harakat | OpenCV subpiksel Ken Burns (ffmpeg zoompan titrashi yo'q), focus nuqtaga yaqinlashish | Rasm ham "kino" bo'lib ko'rinadi |
| Hook | hook_text + eng kuchli kadr 0-soniyada + zarba SFX + birinchi so'z ≤0,3 s (QA tekshiradi) | Shorts'da "Viewed vs swiped away" eng asosiy ko'rsatkich |
| Grafika | libass: karaoke subtitr, callout (katta raqam), kredit, bob nomi | Ovozsiz ko'ruvchilar ham tushunadi; raqam esda qoladi |
| Audio | O'z musiqamiz + whoosh/impact + sidechain ducking + −13/−14 LUFS | Content ID claim yo'q, professional balans |
| Ssenariy | STORY_BIBLE: noyoblik testi (25 ball), 7 hook formulasi, 5 format aylanishi, faktlar 2 manba | Monetizatsiya ("inauthentic/repetitive content") xavfini kamaytiradi |
| O'rganish | LESSONS.md + topics.json | Har yangi talab va analitika keyingi epizodga ta'sir qiladi |

## B. Keyingi bosqich (tanlab qo'shamiz)
1. **Kokoro-82M TTS** (Apache 2.0, ochiq model; inglizcha so'z vaqtlari bilan) — Edge TTS'dan tabiiyroq ovoz, rasmiy litsenziya. CPU'da Actions'da ishlaydi.
2. **Real-ESRGAN** (BSD) — 1080p rasmlarni 4K ga sifatli kattalashtirish (uzun 4K video uchun). CPU'da sekin, faqat hero kadrlar.
3. **RIFE** (MIT) — 25 fps ESA videolarini 50/60 fps ga silliq interpolyatsiya, sekinlatilgan kadrlarda "zinapoya" yo'qoladi.
4. **PySceneDetect** (BSD) — uzun NASA videolaridan eng dinamik sahnalarni avtomatik topish (`in` vaqtini tanlash).
5. **astropy / skyfield / JPL Horizons API** — haqiqiy orbitalar va masofalar bilan three.js sahnalar (masalan asteroid 2029-yildagi yaqinlashuvi aniq trayektoriya bilan).
6. **NASA Exoplanet Archive TAP, CNEOS, arXiv API** — "yangi kashfiyot" formatini avtomatik nomzodlar bilan to'ldirish.
7. **OpenSpace** (MIT, AMNH) — ilmiy aniq koinot vizualizatsiyasi; GPU kerak — sening kompyuteringda hero kadrlar uchun.
8. **ESO Music Archive** (CC BY) — ba'zi uzun videolarda orkestr musiqa (kredit bilan).
9. **Analitika halqasi** — YouTube Studio'dan haftalik "viewed vs swiped", o'rtacha ko'rish foizi → LESSONS.md → hook/format tanlash.
10. **Uzbekcha versiya** — xuddi shu episode.json'dan `uz-UZ-SardorNeural` bilan @koinot_sari uchun (bir manba — ikki kanal).

## C. Mavzu konlari (noyob ma'lumot)
arXiv astro-ph · ESA/Webb · ESO · NOIRLab · NASA SVS · JPL Small-Body DB · CNEOS · NASA Exoplanet Archive · missiya arxivlari (Voyager, Cassini, Juno, Parker, Rosetta, New Horizons) · unutilgan tarixiy voqealar.
