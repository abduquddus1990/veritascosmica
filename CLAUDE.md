# Veritas Cosmica — Claude uchun ko'rsatma

Kanal: YouTube @veritascosmica (ingliz tili). Egasi bilan muloqot: o'zbekcha, "sen".

## Ikki dvigatel
1. **studio/** — asosiy kunlik tizim: haqiqiy 4K/HD kosmik kadrlar (NASA, SVS, ESA/Webb, ESA/Hubble, ESO) + Edge TTS + karaoke subtitr + callout grafika + o'z musiqamiz → GitHub Actions → @YoutubeZanjirBot. Egasi YouTube'ga qo'lda yuklaydi.
2. **solar/, jupiter/, film/** — three.js kinematik 3D sahnalar (haqiqiy kadr yo'q joylar uchun). Render qilingan mp4 → `local:` shot sifatida studio'ga qo'shiladi.

## Ish boshlashdan oldin
- `studio/bible/STORY_BIBLE.md` (ssenariy/hook/vizual qoidalar), `studio/bible/SCHEMA.md` (episode.json), `studio/bible/LESSONS.md` (saboqlar) — HAR SAFAR o'qi.
- Yangi epizodlar: `studio/prompts/weekly_episode.md` bo'yicha.
- Egasi bergan har yangi talab/tanqidni `LESSONS.md` ga yoz — keyingi epizodlar undan kuchliroq bo'lsin.

## Buyruqlar
```bash
pip install -r studio/requirements.txt          # + ffmpeg (libass bilan)
cd studio/pipeline
python schedule.py --list                       # navbat
python render.py <slug> --preview               # tez sinov (yarim o'lcham)
python render.py <slug>                         # to'liq render → build/<slug>/
python schedule.py --slug <slug>                # render + botga yuborish (TG_BOT_TOKEN, TG_ADMIN_CHAT_ID kerak)
```

## Qat'iy qoidalar
- Har kadr kreditli; esa.int kadrlari ishlatilmaydi; NASA/ESA logotiplari yo'q.
- Raqamlar 2 manba bilan; gipoteza gipoteza deb aytiladi; rassom tasviri belgilanadi.
- Hech qanday platformaga avtomatik joylanmaydi — faqat botga yuboriladi.
- Sirlar (token) hech qachon repoga yozilmaydi — faqat GitHub Secrets.
