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
exec flock -n /tmp/vc_tpl.lock $PY tools/tpl.py publish "$@"
