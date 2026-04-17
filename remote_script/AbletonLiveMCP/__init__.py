"""
AbletonLiveMCP Remote Script
Ableton Live MIDI Remote Script that exposes the Live Object Model (LOM) via TCP socket.
Receives JSON commands from the MCP Server and executes them against the Live API.
"""

from __future__ import absolute_import

import json
import socket
import threading
import time
import traceback

try:
    from _Framework.ControlSurface import ControlSurface
except ImportError:
    # Fallback for development/testing outside Ableton
    class ControlSurface:
        def __init__(self, c_instance):
            self._c_instance = c_instance

        def log_message(self, msg):
            print(msg)

        def schedule_message(self, delay, callback):
            callback()

        def song(self):
            return self._c_instance


HOST = "127.0.0.1"
PORT = 9877
BUFFER_SIZE = 1048576  # 1MB


def create_control_surface(c_instance):
    return AbletonLiveMCP(c_instance)


class AbletonLiveMCP(ControlSurface):

    def __init__(self, c_instance):
        super().__init__(c_instance)
        self._server_thread = None
        self._running = False
        self._socket = None
        self.log_message("AbletonLiveMCP: Initializing...")
        self._start_server()

    def disconnect(self):
        self._running = False
        if self._socket:
            try:
                self._socket.close()
            except Exception:
                pass
        self.log_message("AbletonLiveMCP: Disconnected")
        super().disconnect()

    # ── Server ──────────────────────────────────────────────────────────

    def _start_server(self):
        self._running = True
        self._server_thread = threading.Thread(target=self._run_server, daemon=True)
        self._server_thread.start()
        self.log_message(f"AbletonLiveMCP: Server started on {HOST}:{PORT}")

    def _run_server(self):
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._socket.settimeout(1.0)

        try:
            self._socket.bind((HOST, PORT))
            self._socket.listen(5)
        except OSError as e:
            self.log_message(f"AbletonLiveMCP: Failed to bind: {e}")
            return

        while self._running:
            try:
                client, addr = self._socket.accept()
                client.settimeout(10.0)
                threading.Thread(
                    target=self._handle_client, args=(client,), daemon=True
                ).start()
            except socket.timeout:
                continue
            except Exception:
                if self._running:
                    time.sleep(0.5)

    def _handle_client(self, client):
        try:
            data = b""
            while True:
                chunk = client.recv(BUFFER_SIZE)
                if not chunk:
                    break
                data += chunk
                # Try to parse — if valid JSON, process it
                try:
                    request = json.loads(data.decode("utf-8"))
                    break
                except json.JSONDecodeError:
                    continue

            if data:
                request = json.loads(data.decode("utf-8"))
                result = {"status": "error", "message": "Unknown error"}

                # Execute on the main thread via schedule_message
                event = threading.Event()

                def execute():
                    nonlocal result
                    try:
                        result = self._dispatch(request)
                    except Exception as e:
                        result = {"status": "error", "message": str(e)}
                    event.set()

                self.schedule_message(0, execute)
                event.wait(timeout=30)

                if not event.is_set():
                    result = {"status": "error", "message": "Command timed out"}

                response = json.dumps(result)
                client.sendall(response.encode("utf-8"))
        except Exception as e:
            try:
                error_resp = json.dumps({"status": "error", "message": str(e)})
                client.sendall(error_resp.encode("utf-8"))
            except Exception:
                pass
        finally:
            try:
                client.close()
            except Exception:
                pass

    # ── Command Dispatcher ──────────────────────────────────────────────

    def _dispatch(self, request):
        cmd_type = request.get("type", "")
        params = request.get("params", {})

        handler_map = {
            # Connection
            "ping": self._cmd_ping,
            "get_session_info": self._cmd_get_session_info,
            # Transport
            "play": self._cmd_play,
            "stop": self._cmd_stop,
            "stop_all_clips": self._cmd_stop_all_clips,
            "continue_playing": self._cmd_continue_playing,
            "record": self._cmd_record,
            "overdub": self._cmd_overdub,
            "capture_midi": self._cmd_capture_midi,
            "get_tempo": self._cmd_get_tempo,
            "set_tempo": self._cmd_set_tempo,
            "get_time_signature": self._cmd_get_time_signature,
            "set_time_signature": self._cmd_set_time_signature,
            "set_metronome": self._cmd_set_metronome,
            "get_metronome": self._cmd_get_metronome,
            "get_loop": self._cmd_get_loop,
            "set_loop": self._cmd_set_loop,
            "get_song_time": self._cmd_get_song_time,
            "set_song_time": self._cmd_set_song_time,
            "get_swing": self._cmd_get_swing,
            "set_swing": self._cmd_set_swing,
            # Tracks
            "get_tracks": self._cmd_get_tracks,
            "get_track_info": self._cmd_get_track_info,
            "create_midi_track": self._cmd_create_midi_track,
            "create_audio_track": self._cmd_create_audio_track,
            "create_return_track": self._cmd_create_return_track,
            "delete_track": self._cmd_delete_track,
            "duplicate_track": self._cmd_duplicate_track,
            "set_track_name": self._cmd_set_track_name,
            "set_track_color": self._cmd_set_track_color,
            "set_track_volume": self._cmd_set_track_volume,
            "set_track_pan": self._cmd_set_track_pan,
            "set_track_mute": self._cmd_set_track_mute,
            "set_track_solo": self._cmd_set_track_solo,
            "set_track_arm": self._cmd_set_track_arm,
            "set_track_send": self._cmd_set_track_send,
            "get_return_tracks": self._cmd_get_return_tracks,
            "get_master_track": self._cmd_get_master_track,
            "set_master_volume": self._cmd_set_master_volume,
            "set_master_pan": self._cmd_set_master_pan,
            "fold_track": self._cmd_fold_track,
            # Clips
            "get_clips": self._cmd_get_clips,
            "get_clip_info": self._cmd_get_clip_info,
            "create_clip": self._cmd_create_clip,
            "delete_clip": self._cmd_delete_clip,
            "duplicate_clip": self._cmd_duplicate_clip,
            "fire_clip": self._cmd_fire_clip,
            "stop_clip": self._cmd_stop_clip,
            "set_clip_name": self._cmd_set_clip_name,
            "set_clip_color": self._cmd_set_clip_color,
            "set_clip_loop": self._cmd_set_clip_loop,
            "set_clip_gain": self._cmd_set_clip_gain,
            "set_clip_pitch": self._cmd_set_clip_pitch,
            "set_clip_warp_mode": self._cmd_set_clip_warp_mode,
            # MIDI
            "get_notes": self._cmd_get_notes,
            "add_notes": self._cmd_add_notes,
            "remove_notes": self._cmd_remove_notes,
            "replace_all_notes": self._cmd_replace_all_notes,
            "set_notes": self._cmd_set_notes,
            # Scenes
            "get_scenes": self._cmd_get_scenes,
            "create_scene": self._cmd_create_scene,
            "delete_scene": self._cmd_delete_scene,
            "duplicate_scene": self._cmd_duplicate_scene,
            "fire_scene": self._cmd_fire_scene,
            "set_scene_name": self._cmd_set_scene_name,
            "set_scene_color": self._cmd_set_scene_color,
            "set_scene_tempo": self._cmd_set_scene_tempo,
            # Devices
            "get_devices": self._cmd_get_devices,
            "get_device_params": self._cmd_get_device_params,
            "set_device_param": self._cmd_set_device_param,
            "toggle_device": self._cmd_toggle_device,
            "delete_device": self._cmd_delete_device,
            "load_device": self._cmd_load_device,
            "move_device": self._cmd_move_device,
            # Browser
            "browse_items": self._cmd_browse_items,
            "load_browser_item": self._cmd_load_browser_item,
            "search_browser": self._cmd_search_browser,
            # Mixing
            "get_track_meter": self._cmd_get_track_meter,
            "unsolo_all": self._cmd_unsolo_all,
            "unmute_all": self._cmd_unmute_all,
            # Automation
            "get_clip_envelope": self._cmd_get_clip_envelope,
            "set_clip_envelope": self._cmd_set_clip_envelope,
            "clear_clip_envelope": self._cmd_clear_clip_envelope,
            # View
            "set_view": self._cmd_set_view,
            "get_view": self._cmd_get_view,
            "select_track": self._cmd_select_track,
            "select_scene": self._cmd_select_scene,
            # Song properties
            "get_root_note": self._cmd_get_root_note,
            "set_root_note": self._cmd_set_root_note,
            "get_scale_name": self._cmd_get_scale_name,
            "set_scale_name": self._cmd_set_scale_name,
            "undo": self._cmd_undo,
            "redo": self._cmd_redo,
        }

        handler = handler_map.get(cmd_type)
        if handler is None:
            return {"status": "error", "message": f"Unknown command: {cmd_type}"}

        try:
            return handler(params)
        except Exception as e:
            return {"status": "error", "message": f"{cmd_type} failed: {e}\n{traceback.format_exc()}"}

    # ── Helpers ─────────────────────────────────────────────────────────

    def _ok(self, result=None):
        resp = {"status": "success"}
        if result is not None:
            resp["result"] = result
        return resp

    def _get_track(self, index):
        tracks = list(self.song().tracks)
        if 0 <= index < len(tracks):
            return tracks[index]
        raise IndexError(f"Track index {index} out of range (0-{len(tracks) - 1})")

    def _get_clip_slot(self, track_index, scene_index):
        track = self._get_track(track_index)
        slots = list(track.clip_slots)
        if 0 <= scene_index < len(slots):
            return slots[scene_index]
        raise IndexError(f"Scene index {scene_index} out of range")

    def _get_clip(self, track_index, scene_index):
        slot = self._get_clip_slot(track_index, scene_index)
        if slot.has_clip:
            return slot.clip
        raise ValueError(f"No clip at track {track_index}, scene {scene_index}")

    def _track_info(self, track, index):
        info = {
            "index": index,
            "name": track.name,
            "color": track.color,
            "mute": track.mute,
            "solo": track.solo,
            "volume": track.mixer_device.volume.value,
            "pan": track.mixer_device.panning.value,
        }
        if hasattr(track, "arm"):
            info["arm"] = track.arm
        if hasattr(track, "has_midi_input"):
            info["has_midi_input"] = track.has_midi_input
        if hasattr(track, "has_audio_input"):
            info["has_audio_input"] = track.has_audio_input
        if hasattr(track, "is_foldable"):
            info["is_foldable"] = track.is_foldable
        if hasattr(track, "is_grouped"):
            info["is_grouped"] = track.is_grouped
        return info

    def _clip_info(self, clip, track_index, scene_index):
        info = {
            "track_index": track_index,
            "scene_index": scene_index,
            "name": clip.name,
            "color": clip.color,
            "length": clip.length,
            "is_midi_clip": clip.is_midi_clip,
            "is_audio_clip": clip.is_audio_clip,
            "is_playing": clip.is_playing,
            "is_recording": clip.is_recording,
            "looping": clip.looping,
            "loop_start": clip.loop_start,
            "loop_end": clip.loop_end,
            "start_marker": clip.start_marker,
            "end_marker": clip.end_marker,
        }
        if clip.is_audio_clip:
            info["gain"] = clip.gain
            try:
                info["pitch_coarse"] = clip.pitch_coarse
                info["pitch_fine"] = clip.pitch_fine
                info["warp_mode"] = clip.warp_mode
                info["warping"] = clip.warping
            except Exception:
                pass
        return info

    # ── Connection Commands ─────────────────────────────────────────────

    def _cmd_ping(self, params):
        return self._ok({"message": "pong", "version": "1.0.0"})

    def _cmd_get_session_info(self, params):
        song = self.song()
        return self._ok({
            "tempo": song.tempo,
            "signature_numerator": song.signature_numerator,
            "signature_denominator": song.signature_denominator,
            "is_playing": song.is_playing,
            "track_count": len(list(song.tracks)),
            "return_track_count": len(list(song.return_tracks)),
            "scene_count": len(list(song.scenes)),
            "metronome": song.metronome,
            "current_song_time": song.current_song_time,
        })

    # ── Transport Commands ──────────────────────────────────────────────

    def _cmd_play(self, params):
        self.song().start_playing()
        return self._ok()

    def _cmd_stop(self, params):
        self.song().stop_playing()
        return self._ok()

    def _cmd_stop_all_clips(self, params):
        self.song().stop_all_clips()
        return self._ok()

    def _cmd_continue_playing(self, params):
        self.song().continue_playing()
        return self._ok()

    def _cmd_record(self, params):
        self.song().record_mode = not self.song().record_mode
        return self._ok({"record_mode": self.song().record_mode})

    def _cmd_overdub(self, params):
        self.song().overdub = not self.song().overdub
        return self._ok({"overdub": self.song().overdub})

    def _cmd_capture_midi(self, params):
        self.song().capture_midi()
        return self._ok()

    def _cmd_get_tempo(self, params):
        return self._ok({"tempo": self.song().tempo})

    def _cmd_set_tempo(self, params):
        tempo = params.get("tempo", 120.0)
        self.song().tempo = max(20.0, min(999.0, float(tempo)))
        return self._ok({"tempo": self.song().tempo})

    def _cmd_get_time_signature(self, params):
        song = self.song()
        return self._ok({
            "numerator": song.signature_numerator,
            "denominator": song.signature_denominator,
        })

    def _cmd_set_time_signature(self, params):
        song = self.song()
        if "numerator" in params:
            song.signature_numerator = int(params["numerator"])
        if "denominator" in params:
            song.signature_denominator = int(params["denominator"])
        return self._ok({
            "numerator": song.signature_numerator,
            "denominator": song.signature_denominator,
        })

    def _cmd_set_metronome(self, params):
        self.song().metronome = bool(params.get("enabled", True))
        return self._ok({"metronome": self.song().metronome})

    def _cmd_get_metronome(self, params):
        return self._ok({"metronome": self.song().metronome})

    def _cmd_get_loop(self, params):
        song = self.song()
        return self._ok({
            "loop": song.loop,
            "loop_start": song.loop_start,
            "loop_length": song.loop_length,
        })

    def _cmd_set_loop(self, params):
        song = self.song()
        if "enabled" in params:
            song.loop = bool(params["enabled"])
        if "start" in params:
            song.loop_start = float(params["start"])
        if "length" in params:
            song.loop_length = float(params["length"])
        return self._ok({
            "loop": song.loop,
            "loop_start": song.loop_start,
            "loop_length": song.loop_length,
        })

    def _cmd_get_song_time(self, params):
        return self._ok({"current_song_time": self.song().current_song_time})

    def _cmd_set_song_time(self, params):
        self.song().current_song_time = float(params.get("time", 0.0))
        return self._ok({"current_song_time": self.song().current_song_time})

    def _cmd_get_swing(self, params):
        return self._ok({"swing_amount": self.song().swing_amount})

    def _cmd_set_swing(self, params):
        self.song().swing_amount = max(0.0, min(1.0, float(params.get("amount", 0.0))))
        return self._ok({"swing_amount": self.song().swing_amount})

    # ── Track Commands ──────────────────────────────────────────────────

    def _cmd_get_tracks(self, params):
        tracks = []
        for i, track in enumerate(self.song().tracks):
            tracks.append(self._track_info(track, i))
        return self._ok({"tracks": tracks})

    def _cmd_get_track_info(self, params):
        index = int(params["track_index"])
        track = self._get_track(index)
        info = self._track_info(track, index)
        # Add send info
        sends = []
        for j, send in enumerate(track.mixer_device.sends):
            sends.append({"index": j, "name": send.name, "value": send.value})
        info["sends"] = sends
        # Add device info
        devices = []
        for j, device in enumerate(track.devices):
            devices.append({"index": j, "name": device.name, "class_name": device.class_name, "is_active": device.is_active})
        info["devices"] = devices
        return self._ok(info)

    def _cmd_create_midi_track(self, params):
        index = params.get("index", -1)
        self.song().create_midi_track(int(index))
        new_index = len(list(self.song().tracks)) - 1 if index == -1 else index
        track = self._get_track(new_index)
        if "name" in params:
            track.name = params["name"]
        if "color" in params:
            track.color = int(params["color"])
        return self._ok(self._track_info(track, new_index))

    def _cmd_create_audio_track(self, params):
        index = params.get("index", -1)
        self.song().create_audio_track(int(index))
        new_index = len(list(self.song().tracks)) - 1 if index == -1 else index
        track = self._get_track(new_index)
        if "name" in params:
            track.name = params["name"]
        if "color" in params:
            track.color = int(params["color"])
        return self._ok(self._track_info(track, new_index))

    def _cmd_create_return_track(self, params):
        self.song().create_return_track()
        returns = list(self.song().return_tracks)
        track = returns[-1]
        idx = len(returns) - 1
        if "name" in params:
            track.name = params["name"]
        return self._ok(self._track_info(track, idx))

    def _cmd_delete_track(self, params):
        index = int(params["track_index"])
        track = self._get_track(index)
        self.song().delete_track(index)
        return self._ok()

    def _cmd_duplicate_track(self, params):
        index = int(params["track_index"])
        self.song().duplicate_track(index)
        return self._ok()

    def _cmd_set_track_name(self, params):
        track = self._get_track(int(params["track_index"]))
        track.name = params["name"]
        return self._ok()

    def _cmd_set_track_color(self, params):
        track = self._get_track(int(params["track_index"]))
        track.color = int(params["color"])
        return self._ok()

    def _cmd_set_track_volume(self, params):
        track = self._get_track(int(params["track_index"]))
        track.mixer_device.volume.value = max(0.0, min(1.0, float(params["volume"])))
        return self._ok({"volume": track.mixer_device.volume.value})

    def _cmd_set_track_pan(self, params):
        track = self._get_track(int(params["track_index"]))
        track.mixer_device.panning.value = max(-1.0, min(1.0, float(params["pan"])))
        return self._ok({"pan": track.mixer_device.panning.value})

    def _cmd_set_track_mute(self, params):
        track = self._get_track(int(params["track_index"]))
        track.mute = bool(params.get("mute", not track.mute))
        return self._ok({"mute": track.mute})

    def _cmd_set_track_solo(self, params):
        track = self._get_track(int(params["track_index"]))
        track.solo = bool(params.get("solo", not track.solo))
        return self._ok({"solo": track.solo})

    def _cmd_set_track_arm(self, params):
        track = self._get_track(int(params["track_index"]))
        track.arm = bool(params.get("arm", not track.arm))
        return self._ok({"arm": track.arm})

    def _cmd_set_track_send(self, params):
        track = self._get_track(int(params["track_index"]))
        send_index = int(params["send_index"])
        sends = list(track.mixer_device.sends)
        if 0 <= send_index < len(sends):
            sends[send_index].value = max(0.0, min(1.0, float(params["value"])))
            return self._ok({"value": sends[send_index].value})
        raise IndexError(f"Send index {send_index} out of range")

    def _cmd_get_return_tracks(self, params):
        returns = []
        for i, track in enumerate(self.song().return_tracks):
            returns.append(self._track_info(track, i))
        return self._ok({"return_tracks": returns})

    def _cmd_get_master_track(self, params):
        master = self.song().master_track
        return self._ok({
            "volume": master.mixer_device.volume.value,
            "pan": master.mixer_device.panning.value,
        })

    def _cmd_set_master_volume(self, params):
        self.song().master_track.mixer_device.volume.value = max(0.0, min(1.0, float(params["volume"])))
        return self._ok()

    def _cmd_set_master_pan(self, params):
        self.song().master_track.mixer_device.panning.value = max(-1.0, min(1.0, float(params["pan"])))
        return self._ok()

    def _cmd_fold_track(self, params):
        track = self._get_track(int(params["track_index"]))
        if hasattr(track, "fold_state"):
            track.fold_state = int(params.get("fold", not track.fold_state))
            return self._ok({"fold_state": track.fold_state})
        return {"status": "error", "message": "Track is not foldable"}

    # ── Clip Commands ───────────────────────────────────────────────────

    def _cmd_get_clips(self, params):
        track_index = int(params["track_index"])
        track = self._get_track(track_index)
        clips = []
        for i, slot in enumerate(track.clip_slots):
            if slot.has_clip:
                clips.append(self._clip_info(slot.clip, track_index, i))
        return self._ok({"clips": clips})

    def _cmd_get_clip_info(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        return self._ok(self._clip_info(clip, int(params["track_index"]), int(params["scene_index"])))

    def _cmd_create_clip(self, params):
        track_index = int(params["track_index"])
        scene_index = int(params["scene_index"])
        length = float(params.get("length", 4.0))
        slot = self._get_clip_slot(track_index, scene_index)
        slot.create_clip(length)
        clip = slot.clip
        if "name" in params:
            clip.name = params["name"]
        if "color" in params:
            clip.color = int(params["color"])
        return self._ok(self._clip_info(clip, track_index, scene_index))

    def _cmd_delete_clip(self, params):
        slot = self._get_clip_slot(int(params["track_index"]), int(params["scene_index"]))
        slot.delete_clip()
        return self._ok()

    def _cmd_duplicate_clip(self, params):
        track_index = int(params["track_index"])
        scene_index = int(params["scene_index"])
        target_scene = int(params.get("target_scene", scene_index + 1))
        slot = self._get_clip_slot(track_index, scene_index)
        slot.duplicate_clip_to(self._get_clip_slot(track_index, target_scene))
        return self._ok()

    def _cmd_fire_clip(self, params):
        slot = self._get_clip_slot(int(params["track_index"]), int(params["scene_index"]))
        slot.fire()
        return self._ok()

    def _cmd_stop_clip(self, params):
        slot = self._get_clip_slot(int(params["track_index"]), int(params["scene_index"]))
        slot.stop()
        return self._ok()

    def _cmd_set_clip_name(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        clip.name = params["name"]
        return self._ok()

    def _cmd_set_clip_color(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        clip.color = int(params["color"])
        return self._ok()

    def _cmd_set_clip_loop(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        if "looping" in params:
            clip.looping = bool(params["looping"])
        if "loop_start" in params:
            clip.loop_start = float(params["loop_start"])
        if "loop_end" in params:
            clip.loop_end = float(params["loop_end"])
        if "start_marker" in params:
            clip.start_marker = float(params["start_marker"])
        if "end_marker" in params:
            clip.end_marker = float(params["end_marker"])
        return self._ok()

    def _cmd_set_clip_gain(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        clip.gain = max(0.0, min(1.0, float(params["gain"])))
        return self._ok({"gain": clip.gain})

    def _cmd_set_clip_pitch(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        if "coarse" in params:
            clip.pitch_coarse = int(params["coarse"])
        if "fine" in params:
            clip.pitch_fine = float(params["fine"])
        return self._ok()

    def _cmd_set_clip_warp_mode(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        clip.warp_mode = int(params["mode"])
        return self._ok()

    # ── MIDI Commands ───────────────────────────────────────────────────

    def _cmd_get_notes(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        if not clip.is_midi_clip:
            return {"status": "error", "message": "Not a MIDI clip"}
        start = float(params.get("start", 0.0))
        length = float(params.get("length", clip.length))
        pitch_min = int(params.get("pitch_min", 0))
        pitch_max = int(params.get("pitch_max", 127))
        notes = clip.get_notes(start, pitch_min, length, pitch_max - pitch_min + 1)
        note_list = []
        for note in notes:
            note_list.append({
                "pitch": note[0],
                "start": note[1],
                "duration": note[2],
                "velocity": note[3],
                "mute": note[4],
            })
        return self._ok({"notes": note_list})

    def _cmd_add_notes(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        if not clip.is_midi_clip:
            return {"status": "error", "message": "Not a MIDI clip"}
        notes = params.get("notes", [])
        if not notes:
            return {"status": "error", "message": "No notes provided"}
        note_tuples = tuple(
            (int(n["pitch"]), float(n["start"]), float(n["duration"]),
             int(n.get("velocity", 100)), bool(n.get("mute", False)))
            for n in notes
        )
        clip.set_notes(note_tuples)
        return self._ok({"added": len(note_tuples)})

    def _cmd_remove_notes(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        if not clip.is_midi_clip:
            return {"status": "error", "message": "Not a MIDI clip"}
        start = float(params.get("start", 0.0))
        length = float(params.get("length", clip.length))
        pitch_min = int(params.get("pitch_min", 0))
        pitch_max = int(params.get("pitch_max", 127))
        clip.remove_notes(start, pitch_min, length, pitch_max - pitch_min + 1)
        return self._ok()

    def _cmd_replace_all_notes(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        if not clip.is_midi_clip:
            return {"status": "error", "message": "Not a MIDI clip"}
        notes = params.get("notes", [])
        note_tuples = tuple(
            (int(n["pitch"]), float(n["start"]), float(n["duration"]),
             int(n.get("velocity", 100)), bool(n.get("mute", False)))
            for n in notes
        )
        clip.select_all_notes()
        clip.replace_selected_notes(note_tuples)
        return self._ok({"replaced": len(note_tuples)})

    def _cmd_set_notes(self, params):
        """Same as replace_all_notes but clears first."""
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        if not clip.is_midi_clip:
            return {"status": "error", "message": "Not a MIDI clip"}
        # Remove all existing notes
        clip.remove_notes(0, 0, clip.length, 128)
        notes = params.get("notes", [])
        if notes:
            note_tuples = tuple(
                (int(n["pitch"]), float(n["start"]), float(n["duration"]),
                 int(n.get("velocity", 100)), bool(n.get("mute", False)))
                for n in notes
            )
            clip.set_notes(note_tuples)
        return self._ok({"set": len(notes)})

    # ── Scene Commands ──────────────────────────────────────────────────

    def _cmd_get_scenes(self, params):
        scenes = []
        for i, scene in enumerate(self.song().scenes):
            scenes.append({
                "index": i,
                "name": scene.name,
                "color": scene.color,
                "tempo": scene.tempo if hasattr(scene, "tempo") else None,
                "is_triggered": scene.is_triggered,
            })
        return self._ok({"scenes": scenes})

    def _cmd_create_scene(self, params):
        index = int(params.get("index", len(list(self.song().scenes))))
        self.song().create_scene(index)
        scene = list(self.song().scenes)[index]
        if "name" in params:
            scene.name = params["name"]
        return self._ok({"index": index, "name": scene.name})

    def _cmd_delete_scene(self, params):
        index = int(params["scene_index"])
        self.song().delete_scene(index)
        return self._ok()

    def _cmd_duplicate_scene(self, params):
        index = int(params["scene_index"])
        self.song().duplicate_scene(index)
        return self._ok()

    def _cmd_fire_scene(self, params):
        index = int(params["scene_index"])
        scenes = list(self.song().scenes)
        if 0 <= index < len(scenes):
            scenes[index].fire()
            return self._ok()
        raise IndexError(f"Scene index {index} out of range")

    def _cmd_set_scene_name(self, params):
        index = int(params["scene_index"])
        scenes = list(self.song().scenes)
        scenes[index].name = params["name"]
        return self._ok()

    def _cmd_set_scene_color(self, params):
        index = int(params["scene_index"])
        scenes = list(self.song().scenes)
        scenes[index].color = int(params["color"])
        return self._ok()

    def _cmd_set_scene_tempo(self, params):
        index = int(params["scene_index"])
        scenes = list(self.song().scenes)
        if hasattr(scenes[index], "tempo"):
            scenes[index].tempo = float(params["tempo"])
            return self._ok()
        return {"status": "error", "message": "Scene tempo not supported"}

    # ── Device Commands ─────────────────────────────────────────────────

    def _cmd_get_devices(self, params):
        track_index = int(params["track_index"])
        track = self._get_track(track_index)
        devices = []
        for i, device in enumerate(track.devices):
            devices.append({
                "index": i,
                "name": device.name,
                "class_name": device.class_name,
                "is_active": device.is_active,
                "type": str(device.type) if hasattr(device, "type") else "unknown",
            })
        return self._ok({"devices": devices})

    def _cmd_get_device_params(self, params):
        track = self._get_track(int(params["track_index"]))
        devices = list(track.devices)
        device_index = int(params["device_index"])
        if device_index >= len(devices):
            raise IndexError(f"Device index {device_index} out of range")
        device = devices[device_index]
        device_params = []
        for i, param in enumerate(device.parameters):
            device_params.append({
                "index": i,
                "name": param.name,
                "value": param.value,
                "min": param.min,
                "max": param.max,
                "default": param.default_value,
                "is_quantized": param.is_quantized,
            })
        return self._ok({"device": device.name, "parameters": device_params})

    def _cmd_set_device_param(self, params):
        track = self._get_track(int(params["track_index"]))
        devices = list(track.devices)
        device = devices[int(params["device_index"])]
        param_list = list(device.parameters)
        param = param_list[int(params["param_index"])]
        value = float(params["value"])
        value = max(param.min, min(param.max, value))
        param.value = value
        return self._ok({"name": param.name, "value": param.value})

    def _cmd_toggle_device(self, params):
        track = self._get_track(int(params["track_index"]))
        devices = list(track.devices)
        device = devices[int(params["device_index"])]
        # Parameter 0 is typically the device on/off
        on_param = list(device.parameters)[0]
        on_param.value = 0.0 if on_param.value > 0.0 else 1.0
        return self._ok({"is_active": on_param.value > 0.0})

    def _cmd_delete_device(self, params):
        track = self._get_track(int(params["track_index"]))
        device_index = int(params["device_index"])
        track.delete_device(device_index)
        return self._ok()

    def _cmd_load_device(self, params):
        """Load a device by browser URI."""
        uri = params.get("uri", "")
        track_index = int(params.get("track_index", 0))
        if not uri:
            return {"status": "error", "message": "No URI provided"}
        browser = self.song().view.selected_track.application.browser if hasattr(self.song(), "view") else None
        if browser:
            # Navigate browser to load the device
            item = browser.load_uri(uri)
            return self._ok({"loaded": uri})
        return {"status": "error", "message": "Browser not available"}

    def _cmd_move_device(self, params):
        track = self._get_track(int(params["track_index"]))
        source = int(params["device_index"])
        target = int(params["target_index"])
        track.move_device(source, target)
        return self._ok()

    # ── Browser Commands ────────────────────────────────────────────────

    def _cmd_browse_items(self, params):
        try:
            app = self.song().view.selected_track.application if hasattr(self.song(), "view") else None
            if not app or not hasattr(app, "browser"):
                return {"status": "error", "message": "Browser not available"}
            browser = app.browser
            path = params.get("path", "")
            if not path:
                # Return top-level categories
                items = []
                for child in browser.tags:
                    items.append({"name": child.name, "is_folder": child.is_folder})
                return self._ok({"items": items})
            return self._ok({"items": []})
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _cmd_load_browser_item(self, params):
        return {"status": "error", "message": "Use load_device with a URI instead"}

    def _cmd_search_browser(self, params):
        try:
            app = self.song().view.selected_track.application if hasattr(self.song(), "view") else None
            if not app or not hasattr(app, "browser"):
                return {"status": "error", "message": "Browser not available"}
            browser = app.browser
            query = params.get("query", "")
            browser.filter_type = 0  # Reset filter
            items = []
            for item in browser.hotswap_target_list:
                if query.lower() in item.name.lower():
                    items.append({"name": item.name, "uri": item.uri if hasattr(item, "uri") else ""})
            return self._ok({"results": items})
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # ── Mixing Commands ─────────────────────────────────────────────────

    def _cmd_get_track_meter(self, params):
        track = self._get_track(int(params["track_index"]))
        return self._ok({
            "peak_left": track.output_meter_left,
            "peak_right": track.output_meter_right,
        })

    def _cmd_unsolo_all(self, params):
        for track in self.song().tracks:
            track.solo = False
        return self._ok()

    def _cmd_unmute_all(self, params):
        for track in self.song().tracks:
            track.mute = False
        return self._ok()

    # ── Automation Commands ─────────────────────────────────────────────

    def _cmd_get_clip_envelope(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        param_index = int(params.get("param_index", 0))
        try:
            envelope = clip.automation_envelope(param_index)
            if envelope:
                return self._ok({"has_envelope": True})
            return self._ok({"has_envelope": False})
        except Exception:
            return self._ok({"has_envelope": False})

    def _cmd_set_clip_envelope(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        param_index = int(params["param_index"])
        time_val = float(params["time"])
        value = float(params["value"])
        try:
            envelope = clip.automation_envelope(param_index)
            if envelope:
                envelope.insert_step(time_val, 0.0, value)
                return self._ok()
        except Exception as e:
            return {"status": "error", "message": str(e)}
        return {"status": "error", "message": "Could not set envelope"}

    def _cmd_clear_clip_envelope(self, params):
        clip = self._get_clip(int(params["track_index"]), int(params["scene_index"]))
        param_index = int(params["param_index"])
        try:
            envelope = clip.automation_envelope(param_index)
            if envelope:
                envelope.clear()
                return self._ok()
        except Exception as e:
            return {"status": "error", "message": str(e)}
        return {"status": "error", "message": "No envelope to clear"}

    # ── View Commands ───────────────────────────────────────────────────

    def _cmd_set_view(self, params):
        view_name = params.get("view", "Session")
        app = self.song()
        if hasattr(app, "view"):
            if view_name.lower() == "session":
                app.view.selected_track = app.view.selected_track  # Focus session
            return self._ok({"view": view_name})
        return {"status": "error", "message": "View control not available"}

    def _cmd_get_view(self, params):
        return self._ok({"view": "Session"})

    def _cmd_select_track(self, params):
        track = self._get_track(int(params["track_index"]))
        if hasattr(self.song(), "view"):
            self.song().view.selected_track = track
            return self._ok()
        return {"status": "error", "message": "View not available"}

    def _cmd_select_scene(self, params):
        index = int(params["scene_index"])
        scenes = list(self.song().scenes)
        if 0 <= index < len(scenes) and hasattr(self.song(), "view"):
            self.song().view.selected_scene = scenes[index]
            return self._ok()
        return {"status": "error", "message": "Invalid scene or view not available"}

    # ── Song Property Commands ──────────────────────────────────────────

    def _cmd_get_root_note(self, params):
        if hasattr(self.song(), "root_note"):
            return self._ok({"root_note": self.song().root_note})
        return {"status": "error", "message": "root_note not available"}

    def _cmd_set_root_note(self, params):
        if hasattr(self.song(), "root_note"):
            self.song().root_note = int(params["root_note"])
            return self._ok({"root_note": self.song().root_note})
        return {"status": "error", "message": "root_note not available"}

    def _cmd_get_scale_name(self, params):
        if hasattr(self.song(), "scale_name"):
            return self._ok({"scale_name": self.song().scale_name})
        return {"status": "error", "message": "scale_name not available"}

    def _cmd_set_scale_name(self, params):
        if hasattr(self.song(), "scale_name"):
            self.song().scale_name = params["scale_name"]
            return self._ok({"scale_name": self.song().scale_name})
        return {"status": "error", "message": "scale_name not available"}

    def _cmd_undo(self, params):
        self.song().undo()
        return self._ok()

    def _cmd_redo(self, params):
        self.song().redo()
        return self._ok()
