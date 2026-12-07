# Autonauts

Helpers for playing and automating **Autonauts** on Windows: a self-driving
vision agent, and an MCP server that lets an AI assistant see the game window
and send it input.

## Components

### `autonauts-screen` (MCP server)

An MCP server that gives an AI assistant ten tools to screenshot the Autonauts
window (even when covered) and press keys, type text, click, scroll and drag.
Allowlisted to `Autonauts.exe`, every action logged, Scroll Lock is the stop
switch.

```
pip install -r autonauts_mcp/requirements.txt
python autonauts_screen_mcp.py --status      # check the window and allowlist
python autonauts_screen_mcp.py               # run the stdio server
```

Register it in `opencode.json` (already done in this repo) or in any MCP client:

```json
{
  "mcpServers": {
    "autonauts-screen": {
      "command": "python",
      "args": ["H:/OPEN CODE WOW CHAT/Autonauts/autonauts_screen_mcp.py"]
    }
  }
}
```

See [autonauts_mcp/README.md](autonauts_mcp/README.md) for tools, safety rules
and troubleshooting.

### `autonauts_agent` (self-driving loop)

A template-matching agent that observes the game, tracks state, and drives bot
programming through the game UI.

```
pip install -r autonauts_agent/requirements.txt
python -m autonauts_agent.main --debug
```

## Layout

```
autonauts_screen_mcp.py    MCP entry point
autonauts_allowlist.json   executables the MCP server may drive
autonauts_mcp/             MCP server: win32 bindings, capture, input, logging
autonauts_agent/           vision agent: capture, templates, behaviour, overlay
assets/templates/          UI template images used by the agent
smoke_test_mcp.py          dev check: start the MCP server and list its tools
```

## Safety

- Scroll Lock stops the MCP server; touching mouse/keyboard pauses it.
- Only windows whose executable is in `autonauts_allowlist.json` are driven.
- All actions are logged to `%USERPROFILE%\.autonauts-screen\actions.jsonl`
  in a hash chain (`python autonauts_screen_mcp.py --verify-log`).
- Keep a person at the PC; do not run it unattended.

## Provenance

`autonauts_mcp` is an original implementation. It was inspired by the idea of
the `grip-screen` MCP server (a WoW addon-testing tool) but shares no code with
it, and that project's licence does not extend to derivatives.

Autonauts is a game by Denki. This repository is unofficial and not affiliated
with Denki or with any AI assistant vendor.
