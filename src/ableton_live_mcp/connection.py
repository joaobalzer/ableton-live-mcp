"""TCP connection to the AbletonLiveMCP Remote Script running inside Ableton Live."""

import json
import socket
from typing import Any

HOST = "127.0.0.1"
PORT = 9877
TIMEOUT = 15.0
BUFFER_SIZE = 1048576  # 1MB


class AbletonConnection:
    """Sends JSON commands to the Ableton Remote Script over TCP and returns results."""

    def __init__(self, host: str = HOST, port: int = PORT, timeout: float = TIMEOUT):
        self.host = host
        self.port = port
        self.timeout = timeout

    def send(self, command_type: str, params: dict[str, Any] | None = None) -> dict:
        """Send a command to Ableton and return the parsed JSON response."""
        request = {"type": command_type}
        if params:
            request["params"] = params

        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(self.timeout)
                sock.connect((self.host, self.port))
                payload = json.dumps(request).encode("utf-8")
                sock.sendall(payload)
                sock.shutdown(socket.SHUT_WR)

                data = b""
                while True:
                    chunk = sock.recv(BUFFER_SIZE)
                    if not chunk:
                        break
                    data += chunk

            if not data:
                return {"status": "error", "message": "Empty response from Ableton"}

            return json.loads(data.decode("utf-8"))

        except ConnectionRefusedError:
            return {
                "status": "error",
                "message": (
                    "Cannot connect to Ableton Live. "
                    "Make sure Ableton is running and the AbletonLiveMCP "
                    "Remote Script is enabled in Preferences > Link, Tempo & MIDI."
                ),
            }
        except socket.timeout:
            return {"status": "error", "message": "Connection to Ableton timed out"}
        except json.JSONDecodeError:
            return {"status": "error", "message": "Invalid response from Ableton"}
        except Exception as e:
            return {"status": "error", "message": f"Connection error: {e}"}

    def ping(self) -> bool:
        """Check if Ableton is reachable."""
        result = self.send("ping")
        return result.get("status") == "success"
