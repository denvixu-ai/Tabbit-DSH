"""Minimal HTTP service for verifying the Tabbit x dsh closed loop."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import threading
import time
from urllib.parse import parse_qs, urlparse

from . import __version__


class LoopPingState:
    def __init__(self, round_num: int = 1) -> None:
        self.round_num = round_num
        self.started_monotonic = time.monotonic()
        self.started_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
        self.pid = os.getpid()
        self._lock = threading.Lock()
        self.requests_total = 0

    def increment_requests(self) -> int:
        with self._lock:
            self.requests_total += 1
            return self.requests_total


def make_handler(state: LoopPingState) -> type[BaseHTTPRequestHandler]:
    class LoopPingHandler(BaseHTTPRequestHandler):
        def _send_json(self, status_code: int, payload: dict) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            state.increment_requests()
            parsed = urlparse(self.path)

            if parsed.path == "/health":
                # Round 1 intentional gap: uptime_s is omitted so Round 2 can verify loop repair.
                self._send_json(
                    200,
                    {
                        "status": "ok",
                        "version": __version__,
                        "round": state.round_num,
                    },
                )
                return

            if parsed.path == "/metrics":
                self._send_json(
                    200,
                    {
                        "pid": state.pid,
                        "requests_total": state.requests_total,
                        "started_at": state.started_at,
                    },
                )
                return

            if parsed.path == "/echo":
                params = parse_qs(parsed.query)
                msg_list = params.get("msg")
                if not msg_list or not msg_list[0]:
                    self._send_json(400, {"error": "missing msg"})
                    return
                self._send_json(200, {"echo": msg_list[0]})
                return

            self._send_json(404, {"error": "not found"})

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] {self.address_string()} - {format % args}", flush=True)

    return LoopPingHandler


def create_server(host: str = "127.0.0.1", port: int = 18765, round_num: int = 1) -> ThreadingHTTPServer:
    state = LoopPingState(round_num=round_num)
    handler = make_handler(state)
    return ThreadingHTTPServer((host, port), handler)


def main() -> None:
    parser = argparse.ArgumentParser(description="loop-ping verification server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18765)
    parser.add_argument("--round", type=int, default=1)
    args = parser.parse_args()

    server = create_server(host=args.host, port=args.port, round_num=args.round)
    print(f"loop-ping listening on http://{args.host}:{args.port} (round={args.round})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
