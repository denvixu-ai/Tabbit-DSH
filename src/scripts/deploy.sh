#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RUNTIME_DIR="${ROOT_DIR}/src/.runtime"
PID_FILE="${RUNTIME_DIR}/loop_ping.pid"
LOG_FILE="${RUNTIME_DIR}/server.log"
HOST="${LOOP_PING_HOST:-127.0.0.1}"
PORT="${LOOP_PING_PORT:-18765}"
ROUND_NUM="${LOOP_PING_ROUND:-1}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 not found in PATH" >&2
  exit 1
fi

mkdir -p "${RUNTIME_DIR}"

# Stop previous managed instance if running
if [[ -f "${PID_FILE}" ]]; then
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
  fi
  rm -f "${PID_FILE}"
fi

# Start server in background
PYTHONPATH="${ROOT_DIR}/src" nohup python3 -m loop_ping.server \
  --host "${HOST}" --port "${PORT}" --round "${ROUND_NUM}" \
  </dev/null >"${LOG_FILE}" 2>&1 &
NEW_PID=$!
echo "${NEW_PID}" > "${PID_FILE}"

# Wait briefly for health endpoint
for _ in $(seq 1 20); do
  if ! kill -0 "${NEW_PID}" 2>/dev/null; then
    echo "ERROR: loop-ping process exited unexpectedly; see ${LOG_FILE}" >&2
    exit 1
  fi
  if curl -fsS "http://${HOST}:${PORT}/health" >/dev/null 2>&1; then
    echo "DEPLOYED pid=${NEW_PID} url=http://${HOST}:${PORT}"
    exit 0
  fi
  sleep 0.2
done

echo "ERROR: loop-ping did not respond on http://${HOST}:${PORT}/health within timeout" >&2
exit 1
