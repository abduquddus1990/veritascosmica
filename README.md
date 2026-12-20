# Veritas Cosmica — avtomatik 3D kosmik video zavodi

Haftada 2 ta uzun video (4–6 daq, 1920×1080) va har kuni 1 ta short (1080×1920) — to'liq avtomatik, GPU'siz, @YoutubeZanjirBot ga yuboriladi. YouTube'ga egasi qo'lda yuklaydi.

## Qanday ishlaydi
| Qachon | Kim | Nima |
|---|---|---|
| Yakshanba va chorshanba ~21:37 | Claude (rejalashtirilgan vazifa) | mavzu tadqiqoti → ssenariy (1 uzun + 3/4 short) → kerak bo'lsa yangi 3D sahnalar → `episodes/<sana>-<nom>/` + `READY` push |
| Push'dan keyin (~25–40 daq) | GitHub Actions `produce.yml` | ovoz (Edge TTS) → 3D render (~16 server parallel) → grafika + musiqa → Release `ep-<seriya>` → `state/queue.json` → botga "tayyor" xabari |
| Har kuni 21:00, yakshanba 00:00 (Toshkent) | Zanjir serveri cron'i → `tools/publish.py` | dush/pay 21:00 uzun video, har kuni 21:00 short, yakshanba 00:00 8-short → @veritascosmica YouTube (aniq vaqtda) + botga video, YouTube havola va `meta.md` |

## Bir martalik sozlash
1. **GitHub Secrets** — repo → Settings → Secrets and variables → Actions → *New repository secret*:
   - `TG_BOT_TOKEN` — @YoutubeZanjirBot tokeni (BotFather yoki VPS'dagi `Zanjir-loyiha/config.json`)
   - `TG_ADMIN_CHAT_ID` — sening Telegram chat ID'ing (botga avval `/start` yozilgan bo'lsin)
2. **Claude rejalashtirilgan vazifasi** — claude.ai'da yaratilgan; sozlamalarida "Automatically approve" yoqilgan bo'lsin.
3. Sinov: GitHub → Actions → *Daily send* → *Run workflow* (navbatda nima bo'lsa yuboradi).

## VS Code'da ishlash
```bash
git clone https://github.com/abduquddus1990/veritascosmica && cd veritascosmica
pip install -r requirements.txt playwright && python -m playwright install chromium
# ffmpeg: Windows — winget install Gyan.FFmpeg ; Ubuntu/WSL — sudo apt install ffmpeg
```
- **Sahnani ko'rish:** `python -m http.server` → brauzerda `http://localhost:8000/solar/space.html?scene=grs_close&u=0.8`
- **Epizodni tekshirish:** `python tools/series.py validate <seriya>`
- **Epizodni qo'lda ishlab chiqarish:** papka + JSON'lar → `READY` faylini push qil (yoki Actions → *Produce episode* → seriya nomi).
- **Claude Code (VS Code) bilan yangi epizod:** chatga yoz — *"docs/WEEKLY_PROMPT.md bo'yicha yangi epizod tayyorla"*.

## Tuzilma
```
solar/space.html        3D dvigatel (17 sahna, three.js) + solar/assets (teksturalar)
episodes/<seriya>/      <seriya>__long.json, __s1..s4.json, scenes.js (ixtiyoriy), READY
tools/                  narrate · render3d · assemble3d · series · publish · yt_auth
engine/py/, engine/fonts  grafika (ASS), musiqa, Telegram; Anton + Inter (OFL)
docs/                   STORY_BIBLE · SCENES · SCHEMA · WEEKLY_PROMPT · LESSONS · topics.json
state/queue.json        yuborish navbati
```

## Xato bo'lsa
Bot "⛔ … xato" xabarini havola bilan yuboradi. Actions sahifasida qaysi qadam yiqilganini ko'r; ko'p hollarda epizodni qayta ishga tushirish yetadi (Actions → *Produce episode* → *Run workflow* → seriya nomi).
