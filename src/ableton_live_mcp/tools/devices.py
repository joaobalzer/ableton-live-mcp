"""Device and effect tools — manage instruments, audio effects, and parameters."""

import json

from mcp.server.fastmcp import FastMCP

from ableton_live_mcp.connection import AbletonConnection


def register(mcp: FastMCP, conn: AbletonConnection):
    """Register all device tools with the MCP server."""

    @mcp.tool()
    def get_devices(track_index: int) -> str:
        """Get all devices (instruments and effects) on a track.

        Args:
            track_index: Index of the track (0-based)
        """
        result = conn.send("get_devices", {"track_index": track_index})
        if result["status"] == "success":
            devices = result["result"]["devices"]
            if not devices:
                return f"No devices on track {track_index}"
            lines = []
            for d in devices:
                state = "ON" if d["is_active"] else "OFF"
                lines.append(f"  [{d['index']}] {d['name']} ({d['class_name']}) [{state}]")
            return f"Devices on track {track_index}:\n" + "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def get_device_parameters(track_index: int, device_index: int) -> str:
        """Get all parameters of a device with their current values and ranges.

        Args:
            track_index: Index of the track (0-based)
            device_index: Index of the device on the track (0-based)
        """
        result = conn.send("get_device_params", {
            "track_index": track_index, "device_index": device_index,
        })
        if result["status"] == "success":
            r = result["result"]
            lines = [f"Device: {r['device']}"]
            for p in r["parameters"]:
                lines.append(
                    f"  [{p['index']}] {p['name']}: {p['value']:.3f} "
                    f"(range: {p['min']:.1f} - {p['max']:.1f})"
                )
            return "\n".join(lines)
        return result["message"]

    @mcp.tool()
    def set_device_parameter(track_index: int, device_index: int, param_index: int, value: float) -> str:
        """Set a specific parameter of a device.

        Use get_device_parameters first to see available parameters and their ranges.

        Args:
            track_index: Index of the track (0-based)
            device_index: Index of the device (0-based)
            param_index: Index of the parameter (0-based)
            value: New value (will be clamped to the parameter's min/max range)
        """
        result = conn.send("set_device_param", {
            "track_index": track_index,
            "device_index": device_index,
            "param_index": param_index,
            "value": value,
        })
        if result["status"] == "success":
            r = result["result"]
            return f"Parameter '{r['name']}' set to {r['value']:.3f}"
        return result["message"]

    @mcp.tool()
    def toggle_device(track_index: int, device_index: int) -> str:
        """Toggle a device on or off (bypass).

        Args:
            track_index: Index of the track (0-based)
            device_index: Index of the device (0-based)
        """
        result = conn.send("toggle_device", {
            "track_index": track_index, "device_index": device_index,
        })
        if result["status"] == "success":
            state = "ON" if result["result"]["is_active"] else "OFF"
            return f"Device toggled: {state}"
        return result["message"]

    @mcp.tool()
    def delete_device(track_index: int, device_index: int) -> str:
        """Remove a device from a track.

        Args:
            track_index: Index of the track (0-based)
            device_index: Index of the device to remove (0-based)
        """
        result = conn.send("delete_device", {
            "track_index": track_index, "device_index": device_index,
        })
        return "Device deleted" if result["status"] == "success" else result["message"]

    @mcp.tool()
    def load_device(track_index: int, uri: str) -> str:
        """Load a device (instrument or effect) onto a track by its browser URI.

        Args:
            track_index: Index of the track (0-based)
            uri: Ableton browser URI of the device to load
        """
        result = conn.send("load_device", {"track_index": track_index, "uri": uri})
        if result["status"] == "success":
            return f"Loaded device: {result['result']['loaded']}"
        return result["message"]

    @mcp.tool()
    def move_device(track_index: int, device_index: int, target_index: int) -> str:
        """Move a device to a different position in the device chain.

        Args:
            track_index: Index of the track (0-based)
            device_index: Current index of the device (0-based)
            target_index: Target position index (0-based)
        """
        result = conn.send("move_device", {
            "track_index": track_index,
            "device_index": device_index,
            "target_index": target_index,
        })
        return "Device moved" if result["status"] == "success" else result["message"]
