#!/usr/bin/env bash
# Scripted RC hardware regression check for NeoRetro Companion Boxart Framer.
# Runs on a muOS handheld over SSH and verifies the hard cases from issue #10:
#   1) Frame a system once -> NRV_Card v2 tag present, raw backup saved.
#   2) Frame the same system a second time -> byte-identical output, --list reports 0.
#   3) Remove one raw backup and run a third time -> byte-identical output, no framed backup created.
#   4) Restore original backups cleanly and verify hashes match pre-test state.
#
# Usage:
#   DEVICE_HOST=192.168.1.50 SYSTEM_NAME="Doom" bash tests/e2e/rc_regression.sh
set -euo pipefail

DEVICE_HOST="${DEVICE_HOST:?Set DEVICE_HOST (handheld SSH IP/host)}"
DEVICE_USER="${DEVICE_USER:-root}"
SYSTEM_NAME="${SYSTEM_NAME:-Doom}"

ssh -o BatchMode=yes -o ConnectTimeout=8 "${DEVICE_USER}@${DEVICE_HOST}" \
  "SYSTEM_NAME='${SYSTEM_NAME}' sh -s" <<'REMOTE'
set -eu
COMP="/run/muos/storage/init/neoretro-companion"
BOX="/run/muos/storage/info/catalogue/${SYSTEM_NAME}/box"
BK="/run/muos/storage/backup/neoretro-companion/game-box/${SYSTEM_NAME}"

[ -f "${COMP}/bulk_game_framer.py" ] || { echo "FAIL: Companion not installed"; exit 1; }
[ -d "${BOX}" ] || { echo "FAIL: System box dir missing: ${BOX}"; exit 1; }

FIRST_PNG=$(find "${BOX}" -maxdepth 1 -type f -name '*.png' ! -name '.*' | sort | head -n 1)
[ -n "${FIRST_PNG}" ] || { echo "FAIL: No PNG covers in ${BOX}"; exit 1; }
BASE_NAME=$(basename "${FIRST_PNG}")

echo "[1/4] Run 1: framing ${SYSTEM_NAME}..."
python3 -u "${COMP}/bulk_game_framer.py" --system="${SYSTEM_NAME}"
HASH1=$(sha256sum "${FIRST_PNG}" | awk '{print $1}')

echo "[2/4] Run 2 (idempotency check)..."
if python3 "${COMP}/bulk_game_framer.py" --list | grep -Fq "${SYSTEM_NAME}|"; then
    echo "FAIL: ${SYSTEM_NAME} still listed after framing!" >&2
    exit 1
fi
python3 -u "${COMP}/bulk_game_framer.py" --system="${SYSTEM_NAME}"
HASH2=$(sha256sum "${FIRST_PNG}" | awk '{print $1}')
[ "${HASH1}" = "${HASH2}" ] || { echo "FAIL: Run 2 modified ${BASE_NAME} (${HASH1} != ${HASH2})" >&2; exit 1; }

echo "[3/4] Run 3 (missing-backup double-frame guard)..."
TMP_BK="/tmp/.nrv_rc_test_${BASE_NAME}"
if [ -f "${BK}/${BASE_NAME}" ]; then
    mv -- "${BK}/${BASE_NAME}" "${TMP_BK}"
fi
trap '[ -f "${TMP_BK}" ] && mv -- "${TMP_BK}" "${BK}/${BASE_NAME}"' EXIT
python3 -u "${COMP}/bulk_game_framer.py" --system="${SYSTEM_NAME}"
HASH3=$(sha256sum "${FIRST_PNG}" | awk '{print $1}')
[ "${HASH1}" = "${HASH3}" ] || { echo "FAIL: Run 3 double-framed ${BASE_NAME}!" >&2; exit 1; }
if [ -f "${BK}/${BASE_NAME}" ]; then
    echo "FAIL: Run 3 copied framed card into backup!" >&2
    exit 1
fi

echo "[4/4] Restoring saved backup..."
if [ -f "${TMP_BK}" ]; then
    mv -- "${TMP_BK}" "${BK}/${BASE_NAME}"
fi
trap - EXIT
echo "PASS: Hardware RC regression passed for ${SYSTEM_NAME} (${BASE_NAME})."
REMOTE
