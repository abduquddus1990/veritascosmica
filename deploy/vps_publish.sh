#!/usr/bin/env bash
# Zanjir serveri cron'i: 3D epizodlarni aniq vaqtda nashr qilish (GitHub cron soatlab kechikadi).
#   0 20 * * *   → 21:00 slot (yuklab, YouTube'ga publishAt bilan qo'yadi, 21:00 da botga yuboradi)
#   30 23 * * 6  → yakshanba 00:00 slot          30 21 * * * → zaxira (slot bajarilgan bo'lsa hech narsa qilmaydi)
# Qo'lda: ~/veritascosmica/deploy/vps_publish.sh --plan 14 | --now short | --now long
set -uo pipefail
cd ~/veritascosmica || exit 1
git pull -q --ff-only origin main || echo "git pull o'tmadi - mavjud nusxa bilan davom"
PY=~/Zanjir-loyiha/venv/bin/python
eval "$($PY deploy/vps_env.py)"
export VC_STATE_DIR=~/veritas_state PYTHONUNBUFFERED=1
mkdir -p "$VC_STATE_DIR"
exec flock -n /tmp/vc_publish.lock $PY tools/publish.py "$@"
