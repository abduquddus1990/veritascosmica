"""Zanjir serverida: bot tokeni (config.json) va @veritascosmica YouTube tokenidan (pickle) publish.py uchun ENV chiqaradi.
Sirlar repoga yozilmaydi — faqat serverdagi fayllardan o'qiladi.  Ishlatilishi: eval "$(python deploy/vps_env.py)"
"""
import json, os, pickle, shlex

Z = os.path.expanduser("~/Zanjir-loyiha")
cfg = json.load(open(os.path.join(Z, "config.json"), encoding="utf-8"))
env = {"TG_BOT_TOKEN": cfg["telegram_bot_token"], "TG_ADMIN_CHAT_ID": str(cfg["telegram_chat_id"]),
       "YT_CHANNEL_ID": "UCcr4jkC4z0D93K5zrtlkTvw"}
try:
    cr = pickle.load(open(os.path.join(Z, "veritas_youtube_token.pickle"), "rb"))
    env.update(YT_CLIENT_ID=cr.client_id, YT_CLIENT_SECRET=cr.client_secret, YT_REFRESH_TOKEN=cr.refresh_token)
except Exception:
    pass                                    # YouTube'siz — faqat botga
for k, v in env.items():
    print(f"export {k}={shlex.quote(str(v))}")
