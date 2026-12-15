# Veritas Studio — kunlik kosmik video zavodi

Haqiqiy 4K/HD kosmik kadrlar + original ssenariy va ovoz + kinetik grafika + o'z musiqamiz →
**GitHub Actions** (tekin, sening kompyutering kerak emas) → **@YoutubeZanjirBot** → sen YouTube'ga qo'lda yuklaysan.

```
Claude (yak/chor kechqurun)          GitHub Actions (har kuni 04:30 Toshkent)              Sen
 ├ mavzu tadqiqoti (noyoblik testi)   ├ Edge TTS ovoz + so'z vaqtlari                       ├ Telegram'da ko'rasan
 ├ faktlar 2 manba                    ├ NASA/SVS/ESA/ESO kadrlarini yuklash (4K)            ├ meta.md dan sarlavha/tavsif
 ├ episode.json (uzun + 6–8 short)    ├ montaj: Ken Burns, qirqish, sekinlatish            └ YouTube'ga yuklaysan
 └ git push                           ├ grafika: hook, karaoke subtitr, callout, kredit
                                      ├ musiqa + SFX + ducking, −13/−14 LUFS
                                      ├ QA (hook vaqti, shot uzunligi, loudness, kredit)
                                      └ botga: video + meta.md + muqova
```

## O'rnatish (bir marta)

### 1. GitHub Secrets
`github.com/abduquddus1990/veritascosmica` → **Settings → Secrets and variables → Actions → New repository secret**

| Nomi | Qiymati |
|---|---|
| `TG_BOT_TOKEN` | @YoutubeZanjirBot tokeni (BotFather'dan; VPS'dagi `Zanjir-loyiha/config.json` → `telegram_bot_token`) |
| `TG_ADMIN_CHAT_ID` | sening Telegram chat ID'ing (`config.json` → `telegram_chat_id`) |

Botga avval `/start` yozgan bo'lishing kerak (aks holda bot senga yozolmaydi).

### 2. Branchni main'ga qo'shish (VS Code)
```bash
git clone https://github.com/abduquddus1990/veritascosmica && cd veritascosmica
git fetch origin studio-v1 && git checkout main && git merge origin/studio-v1 && git push
```
Cron (har kungi ishga tushish) faqat **main** branchda ishlaydi.

### 3. Sinov
GitHub → **Actions → Veritas Studio → Run workflow** → slug: `_test-parker` → 2–3 daqiqada botga sinov videosi keladi.

## Lokal ishlatish (VS Code terminali)
```bash
# Ubuntu/WSL:  sudo apt install ffmpeg        Windows: winget install Gyan.FFmpeg
pip install -r studio/requirements.txt
cd studio/pipeline
python render.py _test-parker --narration-from ../../output/long/short_parker --preview
python schedule.py --list
```
Natija: `build/<slug>/<slug>.mp4`, `cover.jpg`, `meta.md`, `qa.json`.

## Yangi epizod qo'lda
`studio/episodes/<sana>-short-<nom>/episode.json` yarat (sxema: `bible/SCHEMA.md`), push qil.
Sanasi bugun yoki o'tgan bo'lsa — darhol render bo'lib botga keladi; kelajakdagi sana — o'sha kuni 04:30 da.

## Fayllar
| Fayl | Vazifa |
|---|---|
| `pipeline/tts.py` | Edge TTS, so'z vaqtlari, tinish belgilarini tiklash |
| `pipeline/fetch.py` | NASA Image Library, NASA SVS, ESA/Webb, ESA/Hubble, ESO, url, local |
| `pipeline/visuals.py` | Ken Burns (OpenCV subpiksel), video qirqish/fit/sekinlatish, yulduzli kartochka |
| `pipeline/captions.py` | ASS grafika: hook, karaoke, callout, kredit, bob, CTA, brend |
| `pipeline/music.py` | protsedurali saundtrek + SFX + sidechain ducking + loudnorm |
| `pipeline/render.py` | orkestr + QA + muqova + meta |
| `pipeline/deliver.py` | Telegram (≤50 MB), uzun video → GitHub Release havolasi |
| `pipeline/schedule.py` | navbat: publish_on ≤ bugun → render → yuborish → `state/sent.json` |
| `bible/` | ssenariy biblesi, sxema, saboqlar |
| `prompts/weekly_episode.md` | rejalashtirilgan Claude sessiyasi uchun prompt |

## Litsenziyalar
- Shriftlar: Anton, Inter — SIL OFL 1.1 (`fonts/`).
- Kadrlar: NASA (public domain), ESA/Webb · ESA/Hubble · ESO (CC BY 4.0 — kredit ekranda va tavsifda avtomatik).
- Musiqa: o'zimizniki (protsedurali) — Content ID xavfi yo'q.
