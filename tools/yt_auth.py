"""@veritascosmica uchun YouTube refresh token olish — BIR MARTA, lokal kompyuterda.

  pip install google-auth-oauthlib
  python tools/yt_auth.py C:/Zanjir-loyiha/client_secret.json

Brauzer ochiladi → Google hisobing → "Veritas Cosmica" kanalini tanla → ruxsat ber.
Oxirida GitHub Secrets ga qo'yiladigan 4 ta qiymat chiqadi (repoga hech narsa yozilmaydi).

MUHIM: Google Cloud Console → "OAuth consent screen" (Audience) → Publishing status = "In production".
"Testing" holatida token 7 kunda o'ladi (Zanjir'dagi tokenlar shu sababli noyabrdan beri ishlamayapti).
"""
import json, sys
import requests
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]


def main():
    if len(sys.argv) < 2:
        sys.exit("Ishlatilishi: python tools/yt_auth.py <client_secret.json>")
    secret = sys.argv[1]
    flow = InstalledAppFlow.from_client_secrets_file(secret, SCOPES)
    cr = flow.run_local_server(port=0, access_type="offline", prompt="consent select_account")
    if not cr.refresh_token:
        sys.exit("⛔ refresh_token kelmadi. https://myaccount.google.com/permissions dan ilovani o'chirib, qayta urin.")
    ch = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet", "mine": "true"},
                      headers={"Authorization": f"Bearer {cr.token}"}, timeout=60).json().get("items", [])
    if not ch:
        sys.exit("⛔ Bu hisobda YouTube kanal topilmadi — kirishda 'Veritas Cosmica' kanalini tanla.")
    cid, title = ch[0]["id"], ch[0]["snippet"]["title"]
    print(f"\n✅ Kanal: {title}  ({cid})")
    if "veritas" not in title.lower():
        print("⚠️ Bu 'Veritas Cosmica' emasga o'xshaydi! Noto'g'ri kanal bo'lsa qayta ishga tushirib, to'g'ri kanalni tanla.")
    c = json.load(open(secret, encoding="utf-8"))
    c = c.get("installed") or c.get("web")
    print("\nGitHub → veritascosmica → Settings → Secrets and variables → Actions → New repository secret:\n")
    for k, v in (("YT_CLIENT_ID", c["client_id"]), ("YT_CLIENT_SECRET", c["client_secret"]),
                 ("YT_REFRESH_TOKEN", cr.refresh_token), ("YT_CHANNEL_ID", cid)):
        print(f"  {k}\n    {v}\n")
    print("Bu qiymatlarni hech kimga yuborma va repoga yozma.")


if __name__ == "__main__":
    main()
