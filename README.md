# Ableton Live MCP

**AI-powered control for Ableton Live** — 100+ tools for transport, tracks, clips, MIDI editing, devices, scenes, mixing, automation, browser navigation, and intelligent music generation.

Control Ableton Live with natural language through Claude, Cursor, or any MCP-compatible AI assistant.

```
"Create a 4-bar house beat at 126 BPM with a bass line in C minor"
```

```
User ↔ AI Assistant ↔ MCP Server (Python) ↔ Remote Script ↔ Ableton Live API
```

---

## Features

### Transport Control
Play, stop, record, overdub, capture MIDI, set tempo (20-999 BPM), time signature, metronome, loop, swing, undo/redo.

### Track Management
Create/delete/duplicate MIDI, audio, return, and group tracks. Control volume, pan, mute, solo, arm, sends, color, and routing.

### Clip Operations
Create/delete/duplicate/fire/stop clips. Configure loop settings, gain, pitch, warp mode, and markers.

### MIDI Editing
Add/remove/replace notes, add chords (15 chord types), get notes with full pitch/timing/velocity info.

### Device Control
List devices and parameters, set parameter values, toggle on/off, delete, move, and load devices by URI.

### Scene Management
Create/delete/duplicate/fire scenes. Set name, color, and tempo.

### Mixing & Monitoring
Track meters (L/R peak), session overview, unsolo/unmute all, master volume/pan, select tracks and scenes.

### Automation
Get/set/clear clip automation envelopes.

### Browser
Browse Ableton's library, search for instruments/effects/samples.

### Music Generation
- **Drum patterns**: house, techno, hip-hop, trap, DnB, jazz, funk, reggaeton, bossa nova, afrobeat
- **Basslines**: house, techno, hip-hop, funk, DnB, walking jazz
- **Chord progressions**: pop, jazz II-V-I, 12-bar blues, sad, epic, lo-fi, EDM, R&B
- **Music theory**: 19 scales, note/MIDI conversion, GM drum map

---

## Quick Start

### Prerequisites
- **Ableton Live 11+** (or 10 with limitations)
- **Python 3.10+**
- **uv** package manager (`brew install uv` on macOS)

### 1. Install the Remote Script in Ableton

Copy the Remote Script folder into Ableton's User Remote Scripts directory:

**macOS:**
```bash
cp -r remote_script/AbletonLiveMCP ~/Music/Ableton/User\ Library/Remote\ Scripts/
```

Or manually copy the `remote_script/AbletonLiveMCP` folder to:
- **macOS**: `~/Library/Preferences/Ableton/Live x.x.x/User Remote Scripts/`
- **Windows**: `%APPDATA%\Ableton\Live x.x.x\Preferences\User Remote Scripts\`

Then in Ableton:
1. Go to **Settings → Link, Tempo & MIDI**
2. Under **Control Surface**, select **AbletonLiveMCP**
3. Set Input and Output to **None**

### 2. Configure your AI assistant

#### Claude Desktop
Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "AbletonLiveMCP": {
      "command": "uvx",
      "args": ["ableton-live-mcp"]
    }
  }
}
```

#### Claude Code
```bash
claude mcp add ableton-live-mcp -- uvx ableton-live-mcp
```

#### Cursor
Go to **Settings → MCP → Add new MCP server** and enter:
```
uvx ableton-live-mcp
```

### 3. Start using it!

Open your AI assistant and try:
- "What's the current tempo?"
- "Create a MIDI track called 'Drums'"
- "Generate a techno drum pattern at 130 BPM"
- "Add a C minor 7th chord at beat 0"
- "Set track 0 volume to 0.8"

---

## Development Setup

```bash
# Clone
git clone https://github.com/joaobalzer/ableton-live-mcp.git
cd ableton-live-mcp

# Install in dev mode
pip install -e ".[dev]"

# Run tests
pytest

# Run the server directly
python -m ableton_live_mcp.server
```

---

## Architecture

```
┌─────────────────┐     MCP Protocol      ┌──────────────────┐
│   AI Assistant   │ ◄──────────────────► │   MCP Server     │
│  (Claude, etc.)  │    (stdio/SSE)        │   (Python)       │
└─────────────────┘                        └────────┬─────────┘
                                                    │ TCP :9877
                                                    │ JSON commands
                                           ┌────────▼─────────┐
                                           │  Remote Script    │
                                           │  (inside Ableton) │
                                           │                   │
                                           │  Live Object      │
                                           │  Model (LOM)      │
                                           └───────────────────┘
```

**MCP Server** (`src/ableton_live_mcp/`):
- `server.py` — Main FastMCP server, registers all tools
- `connection.py` — TCP client for communicating with Ableton
- `tools/` — Tool modules (transport, tracks, clips, midi, devices, scenes, mixing, automation, browser)
- `helpers/` — Music theory (scales, patterns, drum/bass generators)

**Remote Script** (`remote_script/AbletonLiveMCP/`):
- `__init__.py` — Ableton Control Surface that runs a TCP socket server, dispatches JSON commands to the Live Object Model API

---

## Tool Reference

| Category | Tools | Examples |
|----------|-------|---------|
| **Transport** | 17 | `play`, `stop`, `set_tempo`, `toggle_metronome`, `undo` |
| **Tracks** | 20 | `create_midi_track`, `set_track_volume`, `set_track_arm` |
| **Clips** | 12 | `create_clip`, `fire_clip`, `set_clip_loop`, `set_clip_pitch` |
| **MIDI** | 6 | `add_notes`, `set_notes`, `remove_notes`, `add_chord` |
| **Devices** | 7 | `get_device_parameters`, `set_device_parameter`, `toggle_device` |
| **Scenes** | 7 | `create_scene`, `fire_scene`, `set_scene_name` |
| **Mixing** | 4 | `get_track_meter`, `get_session_overview`, `select_track` |
| **Automation** | 3 | `set_clip_envelope_point`, `clear_clip_envelope` |
| **Browser** | 2 | `browse_items`, `search_browser` |
| **Generation** | 6 | `generate_drum_beat`, `generate_bass`, `generate_chord_progression` |
| **Theory** | 7 | `list_scales`, `get_scale`, `note_to_midi`, `get_gm_drum_map` |
| **Session** | 2 | `ping_ableton`, `get_session_info` |

**Total: 93 tools**

---

## Examples

### Create a full beat
```
1. "Set tempo to 126 BPM"
2. "Create a MIDI track called 'Drums'"
3. "Generate a house drum pattern on track 0, scene 0, 4 bars"
4. "Create a MIDI track called 'Bass'"
5. "Generate a house bassline in C minor on track 1, scene 0, 4 bars"
6. "Fire scene 0"
```

### Build a chord progression
```
1. "Create a MIDI track called 'Keys'"
2. "Generate an epic chord progression in D major on track 0, scene 0"
3. "What scales work with D major?"
```

### Mix and master
```
1. "Show me the session overview"
2. "Set track 0 volume to 0.75"
3. "Solo track 1"
4. "What are the peak levels on track 0?"
5. "Unsolo all tracks"
```

---

## Troubleshooting

**"Cannot connect to Ableton Live"**
- Make sure Ableton is open
- Check that AbletonLiveMCP is selected as a Control Surface in Ableton's MIDI settings
- Verify port 9877 is not in use: `lsof -i :9877`

**"Command timed out"**
- Some operations are slow in Ableton (loading large presets, etc.)
- Try again or increase the timeout

**Remote Script not appearing in Ableton**
- Ensure the folder is named exactly `AbletonLiveMCP`
- The folder must contain `__init__.py`
- Restart Ableton after copying the script

---

## License

MIT — see [LICENSE](LICENSE)

## Credits

Inspired by the amazing work of the Ableton MCP community, including [ahujasid/ableton-mcp](https://github.com/ahujasid/ableton-mcp), [jpoindexter/ableton-mcp](https://github.com/jpoindexter/ableton-mcp), and [uisato/ableton-mcp-extended](https://github.com/uisato/ableton-mcp-extended).
