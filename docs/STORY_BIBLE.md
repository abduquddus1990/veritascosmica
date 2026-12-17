# Veritas Cosmica — Story Bible (astronom · ssenarist · videograf · kontent-meyker qoidalari)

Har bir ssenariy yozishdan OLDIN to'liq o'qiladi. Har epizoddan keyin `LESSONS.md` yangilanadi.
Kanal va'dasi: **"The universe nobody shows you."** — boshqalar ko'rsatmaydigan, tekshirilgan va yangi koinot faktlari.

---

## 1. Mavzu tanlash — "Noyoblik testi" (25 balldan ≥ 18)

| Mezon | 1 ball | 5 ball |
|---|---|---|
| **Noyoblik** | YouTube'da yuzlab video bor (qora tuynuk, o'lcham taqqoslash) | Mavzu bo'yicha ≤ 3 ta mashhur video, yoki yangi burchak |
| **Yangilik** | 10+ yil oldingi umumiy fakt | So'nggi 24 oy ichidagi birlamchi manba (arXiv, NASA/ESA/ESO press-reliz) yoki unutilgan tarixiy voqea |
| **Kutilmaganlik** | "Quyosh katta" | Intuitsiyaga zid: "Quyosh nuri Yerga 8 daqiqada, lekin yadrodan sirtgacha ~100 000 yilda" |
| **Ko'rsatsa bo'ladi** | Faqat matn/sxema | Haqiqiy 4K kadr yoki SVS ma'lumot-vizualizatsiyasi bor |
| **Bir jumlada ajablantiradi** | Tushuntirish kerak | 8 so'zli hook o'zi yetadi |

**Ma'dan konlari (noyob faktlar shu yerda):**
- arXiv astro-ph (EP, SR, GA, HE) — so'nggi 60 kun; tavsiyalar: "unexpected", "first detection", "anomalous" kalit so'zlari
- ESA/Webb, ESA/Hubble, ESO, NOIRLab, NASA Science press-relizlari (rasm + video bilan birga keladi)
- NASA SVS yangi vizualizatsiyalari (`svs.gsfc.nasa.gov/api/search/?release_date_within=month`)
- JPL Small-Body DB, CNEOS (bolidlar, yaqin o'tgan asteroidlar), NASA Exoplanet Archive (yangi sayyoralar)
- Missiya arxivlari: Voyager, Cassini, Rosetta, New Horizons, Juno, Parker, Galileo, Dawn, Hayabusa2, OSIRIS-REx
- Unutilgan tarix: Karrington 1859, "Wow!" signali, Tunguska, Shoemaker-Levy 9, Kosmos 954, Apollo 12 chaqmoq, Mir yong'ini

**Haddan tashqari ko'p ishlangan (faqat MUTLAQO yangi burchak bilan):** qora tuynuk ichiga tushish, sayyoralar o'lchami taqqoslash, Voyager Golden Record, "koinot qancha katta", Betelgeuse portlashi, Fermi paradoksi umumiy talqinda.

## 2. Faktlar — astronomik halollik
1. Har raqam **2 ta mustaqil manba** bilan (birlamchi manba afzal: maqola, agentlik sahifasi). Manbalar `meta.sources` ga yoziladi.
2. Raqamlar halol yaxlitlanadi va belgilanadi: "about", "over", "almost", "up to". Birliklar: km, km/h, °C (amerikalik auditoriya uchun kerak bo'lsa qavsda °F/miles).
3. Gipoteza ≠ fakt: "astronomers think", "one leading idea", "if confirmed". "Scientists are baffled" kabi yolg'on klikbeyt TAQIQ.
4. Rassom tasviri yoki simulyatsiya bo'lsa shot'ga `"label": "Artist's impression"` / `"Simulation"` / `"Not to scale"`.
5. Yangi kashfiyot bo'lsa: preprint (taqriz qilinmagan) ekanini ayt.
6. Shubhali raqamni ishlatmaslik — eng kuchli, eng ishonchli faktni tanla.

## 3. Hook — birinchi 1,5 soniya (Shorts'ning eng muhim joyi)
YouTube Shorts'da tomoshabin birinchi ~2 soniyada qoladi yoki o'tib ketadi ("Viewed vs swiped away"). Qoidalar:
- **Birinchi kadr = videodagi eng zo'r haqiqiy kadr**, allaqachon harakatda. Logo, qora ekran, fade-in, "Hey guys", "Did you know", "In this video" — TAQIQ.
- **Birinchi so'z ≤ 0,3 s** (QA <0,6 s bo'lmasa xato beradi). Hook jumlasi ≤ 3 s, 6–12 so'z.
- **hook_text** (ekrandagi 2–5 so'z) nutqni TAKRORLAMAYDI — to'ldiradi: nutq "This planet rains glass sideways", ekran "7,000 KM/H WINDS".
- Hook formulalari (navbatlashtir, bir xil formula ketma-ket 2 marta emas):
  1. **Imkonsiz raqam** — "This star spins 716 times a second."
  2. **Paradoks** — "The coldest place we know is inside a fire."
  3. **Tahdid / sanoq** — "In 2029, an asteroid will pass closer than our satellites."
  4. **Ko'z oldida yashiringan** — "You've seen this galaxy. You've never seen what's behind it."
  5. **Afsonani buzish** — "Space isn't silent. NASA recorded this."
  6. **Sen va koinot** — "Every atom of gold you own came from a collision like this."
  7. **Tarixiy zarba** — "In 1859, telegraph wires caught fire. The Sun did it."

## 4. Shorts tuzilmasi (25–45 s, 70–110 so'z, nutq ~160–180 so'z/daq)
| Bo'lim | Vaqt | Vazifa |
|---|---|---|
| `hook` | 0–3 s | Va'da/paradoks + eng kuchli kadr + hook_text |
| `context` | 3–8 s | Bitta jumla: bu nima, qayerda — inson miqyosidagi taqqoslash bilan |
| `escalate` (1–3 ta) | 8–30 s | Har biri yangi kadr + aniq raqam (callout) + kuchayish ("And it gets stranger") |
| `payoff` | oxirgi 5–8 s | Kutilmagan yakun / nega muhim |
| `loop` | oxirgi jumla | Boshiga ulanadigan gap (qayta ko'rishni oshiradi) — CTA yumshoq |

- Har 1,5–3 s da **yangi vizual** (QA: shot ≤ 4,5 s).
- Har shortda kamida 1 ta **callout** (katta raqam) — raqam so'zi aytilgan paytga bog'lanadi (`"word"`).
- 4 ta format aylanadi, kanal "shablon" ko'rinmasin (YouTube "inauthentic/repetitive" siyosati): **Number** · **Myth vs Reality** · **New Discovery** · **History Moment** · **Scale Shock**.

## 5. Uzun video tuzilmasi (4–8 daq, haftada 2 marta)
1. **Cold open (15–25 s):** eng hayratli lahza + savol. Brend/sarlavha keyin.
2. **Va'da (5–10 s):** "By the end, you'll know why…"
3. **4–6 bob** (`chapter`), har biri: mini-hook → dalil (kadr + raqam) → ochiq savol keyingi bobga. Har bob mustaqil tushunarli bo'lsin — shortslar shundan qayta yoziladi.
4. **Har 45–60 s re-hook:** "But that's not the strangest part."
5. **Final:** hayrat + kichik falsafa (1 jumla) + keyingi epizod treyleri.
- Shot uzunligi 3–7 s, ma'lumot-vizualizatsiya (SVS) va 4K kadrlar ustun.

## 6. Vizual grammatika (3D videograf)
- Vizual — asosan o'zimizning 3D kod (`solar/space.html`). NASA'ning ochiq (public domain) kadrlari ruxsat, lekin har videoning umumiy davomiyligidan ko'pi bilan 20%; qolgan ≥80% — o'z 3D kodimiz. Faqat NASA manbalari (nasa.gov, science.nasa.gov, svs.gsfc.nasa.gov, images.nasa.gov); ESA/ESO va boshqalarning kadrlari yo'q. NASA logotipi ishlatilmaydi, "NASA tasdiqlagan" degan taassurot berilmaydi; tavsifga "Footage: NASA" krediti yoziladi. Hozircha dvigatel klip qo'shishni qo'llamaydi — egasi texnik yechimni tasdiqlaguncha hamma kadr 3D. Uslub namunasi: Yupiter epizodi (2026-12-16).
- Bitta uzluksiz kadr bir necha jumla davom etadi — kamera doim sekin harakatda (aylanish, yaqinlashish, sho'ng'ish). Keskin kesimlar emas.
- Masshtab ochilishi: yaqin kadr → keng (yoki aksincha). O'lcham taqqoslashda Yer ishlatiladi.
- Hook kadri — eng kuchli, yaqin va yorqin sahna (vertikalda obyekt kadrni to'ldirsin; mayda obyektli keng kadr bilan short boshlanmasin).
- Callout (katta raqam) y≈40%, subtitr y≈65% — muhim obyekt shu joylarni to'smasin.
- Gipoteza va rassom talqini aytiladi ("hypothesis", "illustration").

## 7. Ovoz va til (ssenarist)
- Ingliz tili, `en-US-AndrewMultilingualNeural` (iliq, ishonchli). Shorts rate +6…+8%, uzun +0…+3%.
- Qisqa gaplar (≤ 14 so'z), faol fe'llar, "you" — tomoshabinni voqea ichiga qo'y.
- Har abzatsda **bitta** g'oya. Sifat o'rniga raqam yoki taqqoslash ("hotter than the Sun's surface" > "extremely hot").
- Inson miqyosidagi taqqoslash: avtobus, futbol maydoni, Nyu-York→Tokio, "every second of your life".
- Taqiqlangan so'zlar: "mind-blowing", "insane", "game-changer", "scientists are baffled", "you won't believe".
- `emph` — 1–3 ta kalit so'z (subtitrda doim aksent rangda).

## 8. Qadoqlash (kontent-meyker)
- **Shorts sarlavha** ≤ 60 belgi: qiziqish + kalit so'z ("This Star Spins 716 Times Per Second"). 3 variant.
- **Uzun sarlavha** ≤ 70 belgi + muqova matni 2–4 so'z (muqovada sarlavhani takrorlama).
- **Tavsif** 1-qator: va'da + kalit so'z; keyin 2–3 jumla, bob vaqtlari (avtomatik), manbalar, kreditlar (avtomatik).
- **Teglar** 8–15; **pinned comment** — mazmunli savol (bahs qo'zg'atadigan, "comment below" emas).
- Instagram matni: 1-qator hook (≤125 belgi), 3–6 heshteg.

## 9. YouTube siyosati (monetizatsiya xavfsizligi)
- Bizning qo'shgan qiymatimiz: original ssenariy, original diktor, montaj, grafika, infografika, o'z musiqamiz. Kadrni hech qachon izohsiz/tahrirsiz joylamaymiz.
- Bir xil shablon ketma-ket emas — formatlar va hook turlari aylanadi (§3, §4).
- Fotorealistik sintetik kadr (CGI rassom tasviri haqiqatdek ko'rinsa) → `"synthetic": true` (meta.md da "Altered or synthetic content: HA").
- NASA/ESA logotiplari ishlatilmaydi, ular bizni "tasdiqlagan"dek ko'rsatilmaydi.

## 10. Jadval
- Uzun video: **dushanba va payshanba** (`publish_on`), shortslar shu videoning boblaridan, har kuni 2 ta (`slot` 07:00 va 19:00 — sen qo'lda yuklash vaqti; bot ertalab 04:30 da ikkalasini yuboradi).
- Bir uzun video = 6–8 short (keyingi 3–4 kun). Shortslar uzun videoni takrorlamaydi — har biri bitta "atomar" g'oya, o'z hooki bilan, qayta render (kesib olinmaydi).
