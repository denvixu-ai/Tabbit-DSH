#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PID_FILE="${ROOT_DIR}/src/.runtime/loop_ping.pid"

if [[ ! -f "${PID_FILE}" ]]; then
  echo "NOT_RUNNING (no pid file)"
  exit 0
fi

OLD_PID="$(cat "${PID_FILE}" 2>/dev/null || true)"
if [[ -n "${OLD_PID}" ]] && kill -0 "${OLD_PID}" 2>/dev/null; then
  kill "${OLD_PID}" 2>/dev/null || true
  for _ in $(seq 1 10); do
    if ! kill -0 "${OLD_PID}" 2>/dev/null; then
      break
    fi
    sleep 0.2
  done
  if kill -0 "${OLD_PID}" 2>/dev/null; then
    kill -9 "${OLD_PID}" 2>/dev/null || true
  fi
  echo "STOPPED pid=${OLD_PID}"
else
  echo "STALE_PID_CLEANED"
fi

rm -f "${PID_FILE}"
