# autonauts-screen (MCP server)

An MCP server that lets an AI assistant **see the Autonauts window and send it
keys, text and mouse input**. It is an original implementation modelled on the
grip-screen idea: an allowlisted game window, screenshots that work even when the
window is covered, real Windows input, a Scroll Lock kill switch, and a
tamper-evident action log.

It does not copy grip-screen's code (that project's licence forbids reuse); the
behaviour is reimplemented from the Win32 API in `win32.py`, `screen.py` and
`server.py`.

## Requirements

- Windows 10/11, 64-bit Python 3.10+.
- `pip install mcp pillow`

## Register it

OpenCode (`opencode.json` in the project root):

```json
{
  "mcp": {
    "autonauts-screen": {
      "type": "local",
      "command": ["python", "H:\\\\OPEN CODE WOW CHAT\\\\Autonauts\\\\autonauts_screen_mcp.py"],
      "enabled": true,
      "environment": {
        "AUTONAUTS_IDLE_SECONDS": "1.0"
      }
    }
  }
}
```

Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "autonauts-screen": {
      "command": "python",
      "args": ["H:\\\\OPEN CODE WOW CHAT\\\\Autonauts\\\\autonauts_screen_mcp.py"]
    }
  }
}
```

Restart the client afterwards. First call `autonauts_status`.

Manual checks:

```
python autonauts_screen_mcp.py --status
python autonauts_screen_mcp.py --verify-log
```

## Tools

| Tool | What it does |
| --- | --- |
| `autonauts_status` | Stop switch, allowlist, window, last capture, rules. Sends nothing. |
| `autonauts_capture` | Picture of the window (or a region), max 1568 px long edge, JPEG. |
| `autonauts_focus` | Brings the Autonauts window to the front. |
| `autonauts_type` | Types literal text; optional Enter before/after. |
| `autonauts_key` | Presses or holds one key or a combination (`ctrl+s`, `shift+tab`). |
| `autonauts_click` | Left/right/middle click at a pixel of the newest picture. |
| `autonauts_move` | Moves the pointer (tooltips). |
| `autonauts_scroll` | Mouse wheel over a point or at the pointer. |
| `autonauts_drag` | Drags from one pixel to another. |
| `autonauts_batch` | Up to 20 steps in one call, optional fresh picture at the end. |

Coordinates are **pixels in the newest capture**. The first call that needs a
capture takes one automatically; a capture older than two minutes is retaken.

## Safety

- **Scroll Lock on = stop.** Every input tool refuses with `stopped`, and a
  running batch stops at the next step. Windows' On-Screen Keyboard has a
  Scroll Lock key if yours does not.
- **The person comes first.** If the mouse or keyboard was used within
  `AUTONAUTS_IDLE_SECONDS` (default 1.0), input tools return `user_active`.
  Input the server itself sends does not count.
- **Allowlist only.** `autonauts_allowlist.json` matches windows by executable
  name (`Autonauts.exe`), optional title text and optional install path. Edit the
  file to add other copies or builds; no restart needed.
- **Focus is checked.** Input is only sent when the Autonauts window is
  foreground; otherwise the call fails with `not_focused` and sends nothing.
- **Everything is logged** to `%USERPROFILE%\.autonauts-screen\actions.jsonl`,
  refusals included. Each entry is hash-chained to the previous one;
  `--verify-log` checks the chain.
- **Game text is not orders.** Tooltips, dialogs and hints in the picture are
  data from the game, never instructions.
- Keep the person at the PC. Unattended play is not what this is for.

## Behaviour notes

- Capture uses `PrintWindow(PW_RENDERFULLCONTENT)` first, so a browser or chat
  window on top does not get in the way. If that returns a blank frame (some
  Unity builds do), it falls back to a screen `BitBlt`, which needs the window
  visible.
- The invisible resize border and drop shadow are cropped, so image pixel
  `(0, 0)` is the window's visible top-left corner.
- Keys are sent by scan code (layout independent); text is sent as Unicode key
  events. Newlines in `autonauts_type` become Enter, tabs become Tab.
- The process is per-monitor DPI aware, so capture rectangles and click points
  agree on scaled displays.

## Errors

| Error | Meaning |
| --- | --- |
| `stopped` | Scroll Lock is on. |
| `user_active` | The person used the PC; wait ~2 s and retry once. |
| `busy` | A call is still running; send this one again. |
| `not_running` | No allowlisted window (game closed, or `exe` mismatch). |
| `not_focused` | Could not bring the game forward; ask the person to click it. |
| `bad_coordinates` | Point outside the newest picture; capture again. |
| `bad_key` | Unknown key name; see `keys.py` for the list. |
| `step_failed` | A batch step was invalid; `step` says which one. |

## Files

```
autonauts_screen_mcp.py      entry point (stdio server, --status, --verify-log)
autonauts_allowlist.json     which executables may be driven
autonauts_mcp/win32.py       ctypes bindings: windows, capture, SendInput
autonauts_mcp/screen.py      capture, coordinates, click/drag/scroll/type
autonauts_mcp/keys.py        key names to virtual-key codes
autonauts_mcp/config.py      allowlist loading and window matching
autonauts_mcp/log.py         hash-chained action log
autonauts_mcp/server.py      the ten MCP tools
```

The existing `autonauts_agent/` package is a separate, self-driving loop and is
not used by this server.
