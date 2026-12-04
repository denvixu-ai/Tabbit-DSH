"""Unit tests for loop-ping HTTP endpoints."""

from __future__ import annotations

import json
import os
import sys
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

# Allow running `python3 -m unittest discover -s src/tests` from repo root.
SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from loop_ping.server import create_server  # noqa: E402


class TestLoopPingServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = create_server(host="127.0.0.1", port=0, round_num=1)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def _get_json(self, path: str) -> tuple[int, dict]:
        url = f"http://127.0.0.1:{self.port}{path}"
        with urlopen(url, timeout=3) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_health_endpoint(self) -> None:
        status, data = self._get_json("/health")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ok")
        self.assertIn("version", data)
        self.assertEqual(data["round"], 1)

    def test_metrics_endpoint(self) -> None:
        status, data = self._get_json("/metrics")
        self.assertEqual(status, 200)
        self.assertIsInstance(data["pid"], int)
        self.assertGreaterEqual(data["requests_total"], 1)
        self.assertIn("started_at", data)

    def test_echo_ok(self) -> None:
        status, data = self._get_json("/echo?msg=hello_loop")
        self.assertEqual(status, 200)
        self.assertEqual(data, {"echo": "hello_loop"})

    def test_echo_missing_msg(self) -> None:
        with self.assertRaises(HTTPError) as ctx:
            self._get_json("/echo")
        self.assertEqual(ctx.exception.code, 400)
        payload = json.loads(ctx.exception.read().decode("utf-8"))
        self.assertEqual(payload, {"error": "missing msg"})

    def test_not_found(self) -> None:
        with self.assertRaises(HTTPError) as ctx:
            self._get_json("/unknown")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
