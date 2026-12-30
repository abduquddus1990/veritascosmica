# O'rganilgan saboqlar (har sessiya o'qiydi va oxiriga qo'shadi)

Format: `- YYYY-MM-DD [manba: foydalanuvchi | analitika | QA | o'zim] saboq`

## Foydalanuvchi talablari (doimiy)
- 2026-12-15 [foydalanuvchi] Eng kuchli variantni birinchi taklif qil; grafika, ssenariy va target qoidalari maksimal darajada.
- 2026-12-15 [foydalanuvchi] YouTube va boshqa tarmoqlarda KAM uchraydigan ma'lumotlar; video boshida tomoshabinni ushlash — ustuvor.
- 2026-12-16 [foydalanuvchi] NASA rasmlari ketma-ketligi (Ken Burns) EMAS — kinematik 3D kadrlar kerak: kamera ichida harakat, uzluksiz sahnalar (koinot_sari namunalari uslubida). GPU yo'q — CPU/swiftshader render.
- 2026-12-16 [foydalanuvchi] Uzun video 4–5 daqiqa + 3–4 short; haftada 2 uzun (dush/pay), short har kuni; hammasi avtomatik → @YoutubeZanjirBot.
- 2026-12-16 [foydalanuvchi] Avval taklif, keyin kod — maslahatlashmasdan kod yozilmasin.
- 2026-12-17 [foydalanuvchi] NASA ochiq kadrlari ruxsat, lekin videoning 20% idan oshmasin; qolgani o'z 3D kodimiz.
- 2026-12-17 [foydalanuvchi] 10 ta tasdiqlangan ssenariy `docs/SCENARIOS.md` da — keyingi 10 ta uzun video shu tartibda ishlanadi.
- 2026-12-15 [foydalanuvchi] Uzun video haftada 2 marta, shortslar har kuni shu videodan; hammasi @YoutubeZanjirBot ga, YouTube'ga qo'lda yuklanadi.
- [kosmik-3d-shorts skill] Quyosh 1-versiyasi (tekis kesim/protsedurali tekstura) "ko'ngil to'lmadi" — oddiy vizualdan qochish.
- [kosmik-3d-shorts skill] CTA nozik bo'lsin (ingichka shrift, shaffof), baqiroq emas.

- 2026-12-17 [foydalanuvchi] Yangi generatsiyadan tayyor videolar avtomatik botga ketsin — lokal `tools/send_new.py` (VS Code, --watch).
- 2026-12-17 [foydalanuvchi] Jadval: uzun video dush/pay 21:00, shortlar har kuni 21:00, 8-short yakshanba 00:00 — botga HAM, @veritascosmica YouTube'ga HAM avtomatik (`publish.yml`). Har epizodda 4 short.

## Texnik
- 2026-12-20 [o'zim] GitHub schedule cron 4–5 soat kechikdi (20:30 → 01:00) — aniq vaqtli nashr Zanjir serveri cron'iga ko'chirildi. Telegram'ga 46 MB video yuborish write-timeout bilan yiqildi — uzun ko'rinish 30 MB, qayta urinish, o'tmasa havola. Bitta uzun video xatosi shortlar zanjirini to'xtatmasin.
- 2026-12-16 [QA] Yupiter: 17 sahna, 1080p kadr ~0,5 s (swiftshader); 4:30 video 17 serverda ~20 daq. Vertikal short hooki keng barisentr kadri bilan zaif chiqdi — hookka yaqin kadr qo'y.
- 2026-12-16 [QA] Ichki tuzilma (core_fuzzy) kesigi sun'iy ko'rinadi — keyingi safar ranglarini yaxshila.
- 2026-12-15 [QA] Sinov: 22,6 s short, 6 shot, preview render ~12 s (2 yadro). Uzun 1080p ~ real vaqtdan 1–2× sekin.
- 2026-12-15 [o'zim] Edge TTS so'zlarida tinish belgisi yo'q — tts.restore_punct ssenariydan tiklaydi.

- 2026-12-17 [o'zim] Voyager: 6 yangi sahna (zond modeli, Io shleyfi, geliosfera, yorug'lik-kuni soati). Zond orqadan yoritilsa qora dog' bo'lib chiqadi — hook kadrida Quyoshni yon tomonga qo'y; mitti nuqta (Pale Blue Dot) uchun sprayt ≥2 birlik (100 birlik masofada) bo'lmasa ko'rinmaydi.
- 2026-12-17 [o'zim] Payshanba kuni qo'lda ishga tushirilganda keyingi bo'sh slot (dushanba) olindi — navbatdagi seriya shortslari bilan to'qnashmasin.

## Analitika (sen YouTube Studio'dan yuborgan raqamlar)
<!-- - 2026-12-22 [analitika] "Number" formatli shortlarda viewed-vs-swiped 68%, "History" 54% → Number'ni ko'paytir -->
- 2026-12-20: Tashqi teksturalar (Solar System Scope, CC BY 4.0) uchun kredit har YouTube tavsifida bo'lishi shart — util.TEXTURE_CREDIT, publish.py eski md'larga ham qo'shadi. Venera namunasi: teksturasiz, to'liq protsedurali shader (templates/planet/venus.html).
- 2026-12-20: Egasi asteroid shablonini juda yoqtirdi va "xuddi shu tartibda" ko'p video so'radi → AI'siz shablon oqimi (tools/tpl.py): har kuni 05:00/22:30, uz (Koinot sari) + en (Veritas). Zanjir serveri (2 yadro, 1 GB) Chromium render uchun juda kuchsiz — render Actions'da, server faqat musiqa qo'shib nashr qiladi.
- 2026-12-20: Ikki tilli shablonda 3D bir marta (mode=3d), matn har til uchun shaffof qatlam (mode=ui) — ffmpeg overlay; render vaqti ~2 baravar qisqaradi.
- 2026-12-20: Protsedurali rangda OutputPass sRGB'ga o'giradi: yorqin to'q sariq uchun chiziqli rang (1, .2, .01) kabi bo'lishi kerak, aks holda bejga aylanadi. Jismdagi belgi (Katta Qizil Dog', Pluton yuragi) kamera tomoniga `face` uniformi bilan qo'yiladi.
- 2026-12-21: @veritascosmica'ga faqat o'z 3D pipeline'imiz yuklaydi, qayta joylash yo'q. Eski Koinot→Veritas navbati xira, manbasi noma'lum rasmli Titan videosini chiqardi; uni "6 slotdan keyin" emas, darhol o'chirish kerak edi.
- 2026-12-21: Server cron'i vaqt zonasi o'zgargach qayta ishga tushirilishi shart (aks holda UTC'da qoladi, 5 soat siljiydi). Yangi cron qo'shilgach skript +x ekanini va birinchi haqiqiy ishga tushishni log'dan tekshir; qo'lda --dry yetarli emas.
- 2026-12-24 [o'zim] Saturn: 5 asosiy yangi sahna (sat_hero, ring_skim, ring_edge, ring_rain+cassini_dive, ring_fade/ring_form). Quyosh kamera bilan bir tomonda bo'lsa sayyora tekis chiqadi — yon tomondan (~60–90°) yorit: terminator va halqadagi soya hajm beradi. Yaqin kadrda terminator kameraga qirradan tushsa sayyora chekkasi tik chiziqdek kesilgan ko'rinadi — quyoshni kamera tomonga bur. Halqa bo'laklari: near .0003 kerak, boshqa sahnalarda .01 ga qaytar; vertikalda masofani ~0,75× qisqartir.
- 2026-12-24 [o'zim] Ssenariydagi "futbol maydoni → qog'ozdan yupqa" taqqoslashini hisobladim: 270 000 km → 100 m bo'lsa 10 m → ~3,7 µm (qog'ozdan ~25× yupqa). Taqqoslashlarni har doim arifmetika bilan tekshir. Yosh halqalar — bahsli: qarshi dalil (Hyodo 2024) ssenariyda aytiladi.
- 2026-12-28 [o'zim] Triton: 7 yangi sahna (nep_hero, nep_orbits, triton_close, triton_geyser, triton_capture, triton_spiral, nep_ring). Protsedurali muz ShaderMaterial'da chiziqli rang ~0,3 dan oshmasin — aks holda OutputPass oqartirib yuboradi (birinchi kadr butunlay oq chiqdi). Qutbdagi geyzer uchun kamera `up` = sirt normali bo'lishi shart (aks holda shleyf teskari osilib turadi) — boshqa sahnalarda up=(0,1,0) ga qaytar.
- 2026-12-28 [o'zim] Yagona manba bergan raqamni yaxlitlamay, oraliq bilan ayt: Triton parchalanishi Chyba 1989 bo'yicha 1,4–3,6 mlrd yil (ommabop saytlar faqat 3,6 ni yozadi). Callout "word" ga defisli son ("twenty-seven") qo'yma — TTS so'z chegarasi bilan mos kelmasligi mumkin.
- 2026-12-31 [o'zim] Parker: 7 yangi sahna (psp_hero, psp_shield, psp_orbits, psp_venus, psp_corona, psp_switch, psp_earth). Yorug'lik/halo billboard'i (mkGlow kabi) obyekt `scale` ni e'tiborsiz qoldiradi — o'lcham uchun uniform (`sz`) kerak; dinamik Points/Line'larga `frustumCulled=false` qo'y (aks holda keyingi sahnada yo'qolib qoladi). MeshStandard'da metalness yuqori bo'lsa (envMap yo'q) model qop-qora chiqadi — ≤0,25. Quyosh sirti yaqin kadrida bloom'ni ~0,2 ga tushir, korona k≈0,3, aks holda kadr oqarib ketadi.
- 2026-12-31 [o'zim] Mavzu oldin short sifatida ishlatilgan bo'lsa (Parker tezligi, 12-15), yangi shortslar boshqa burchakdan: Venera tormozi, qalqon, korona paradoksi, switchback. Callout "word" — ssenariydagi raqam aynan yozilganidek ("107,000"), so'z bilan emas.
