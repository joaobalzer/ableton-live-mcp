"""Tests for the TCP connection module."""

import json
import socket
import threading

import pytest

from ableton_live_mcp.connection import AbletonConnection


def _make_mock_server(port: int, response: dict):
    """Create a simple TCP server that returns a fixed JSON response."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", port))
    server.listen(1)
    server.settimeout(5.0)

    def handle():
        try:
            client, _ = server.accept()
            data = b""
            while True:
                chunk = client.recv(4096)
                if not chunk:
                    break
                data += chunk
            reply = json.dumps(response).encode("utf-8")
            client.sendall(reply)
            client.close()
        except Exception:
            pass
        finally:
            server.close()

    thread = threading.Thread(target=handle, daemon=True)
    thread.start()
    return thread


class TestAbletonConnection:
    def test_send_success(self):
        port = 19877
        expected = {"status": "success", "result": {"message": "pong", "version": "1.0.0"}}
        _make_mock_server(port, expected)

        conn = AbletonConnection(port=port, timeout=5.0)
        result = conn.send("ping")

        assert result["status"] == "success"
        assert result["result"]["message"] == "pong"

    def test_send_with_params(self):
        port = 19878
        expected = {"status": "success", "result": {"tempo": 128.0}}
        _make_mock_server(port, expected)

        conn = AbletonConnection(port=port, timeout=5.0)
        result = conn.send("set_tempo", {"tempo": 128.0})

        assert result["status"] == "success"
        assert result["result"]["tempo"] == 128.0

    def test_connection_refused(self):
        conn = AbletonConnection(port=19999, timeout=1.0)
        result = conn.send("ping")

        assert result["status"] == "error"
        assert "Cannot connect" in result["message"]

    def test_ping_success(self):
        port = 19879
        expected = {"status": "success", "result": {"message": "pong"}}
        _make_mock_server(port, expected)

        conn = AbletonConnection(port=port, timeout=5.0)
        assert conn.ping() is True

    def test_ping_failure(self):
        conn = AbletonConnection(port=19998, timeout=1.0)
        assert conn.ping() is False
