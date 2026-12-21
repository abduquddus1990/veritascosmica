#!/usr/bin/env bash
# Zanjir serveri cron'i: shablon videolarni (tools/tpl.py) jadval bo'yicha nashr qilish.
#   0 5 * * *  va  30 22 * * *  → slot;   20 5 * * *  va  50 22 * * *  → zaxira (bajarilgan bo'lsa hech narsa qilmaydi)
# Qo'lda: ~/veritascosmica/deploy/vps_tpl.sh --dry   |   --at "2026-12-21 05:00"
set -uo pipefail
cd ~/veritascosmica || exit 1
git pull -q --ff-only origin main || echo "git pull o'tmadi - mavjud nusxa bilan davom"
PY=~/Zanjir-loyiha/venv/bin/python
eval "$($PY deploy/vps_env.py)"
export VC_STATE_DIR=~/veritas_state PYTHONUNBUFFERED=1
mkdir -p "$VC_STATE_DIR"
# @veritascosmica'ga faqat o'z 3D pipeline'imiz yuklaydi: Zanjir'dagi eski Koinot→Veritas navbati doim o'chiq
(cd ~/Zanjir-loyiha && $PY -c "
from modules.bot_controls import read_controls, write_controls
if read_controls().get('veritas_youtube_enabled', True):
    write_controls({'veritas_youtube_enabled': False}); print('eski veritas navbati qayta ochirildi')") || echo "OGOHLANTIRISH: veritas_youtube_enabled=false qoyilmadi"
exec flock -n /tmp/vc_tpl.lock $PY tools/tpl.py publish "$@"
