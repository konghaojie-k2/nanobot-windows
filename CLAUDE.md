# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Windows one-click installer** for [HKUDS/nanobot](https://github.com/HKUDS/nanobot), a lightweight AI assistant framework. It provides a GUI for configuring LLM providers and messaging platforms (primarily Feishu).

## Common Commands

```bash
# Install dependencies (using uv)
uv venv .venv
uv pip install --python .venv/Scripts/python.exe flask pyinstaller
uv pip install --python .venv/Scripts/python.exe typer litellm pydantic pydantic-settings websockets websocket-client httpx oauth-cli-kit loguru readability-lxml rich croniter dingtalk-stream python-telegram-bot lark-oapi socksio python-socketio msgpack slack-sdk slackify-markdown python-socks prompt-toolkit mcp json-repair chardet openai tiktoken

# Package as standalone EXE
.venv/Scripts/python.exe -m PyInstaller config_ui/pyinstaller.spec --clean

# Copy EXE to root
cp dist/Nanobot.exe .

# Run packaged EXE
Nanobot.exe

# Run in direct mode (skip config UI)
Nanobot.exe --run
```

## Architecture

### Directory Structure
```
nanobot-windows/
├── install.bat           # Windows installer script
├── build.bat            # PyInstaller packaging script
├── Nanobot.exe          # Packaged executable (generated)
├── nanobot_src/         # Embedded nanobot source (from parent dir)
│   ├── nanobot/         # Core AI framework
│   │   ├── agent/       # Agent loop, memory, tools
│   │   ├── channels/   # Feishu, Telegram, Slack, etc.
│   │   ├── providers/  # LLM providers (OpenAI, Anthropic, etc.)
│   │   ├── cli/        # CLI commands
│   │   └── ...
│   ├── bridge/         # WhatsApp bridge (Node.js)
│   └── pyproject.toml
└── config_ui/          # Flask web config UI
    ├── server.py       # Flask server with REST API
    ├── pyinstaller.spec
    └── templates/index.html
```

### Key Files

- **`config_ui/server.py`**: Main entry point with dual-mode support:
  - Default: Starts Flask config UI in browser
  - `--run` flag: Runs nanobot directly (no config UI)
- **`config_ui/pyinstaller.spec`**: PyInstaller configuration - includes nanobot_src in the package

### Config Storage

User configuration is stored at: `%USERPROFILE%\.nanobot\config.json`

Runtime logs at: `%USERPROFILE%\.nanobot\logs\nanobot.log`

## Development Notes

- The project embeds the full nanobot source in `nanobot_src/` to enable offline operation
- When running in development, the server.py prioritizes local source over PyPI installation
- The `--run` parameter in both EXE and server.py launches nanobot gateway directly
- PyInstaller packaging includes all hidden imports for nanobot dependencies (LLM providers, messaging platforms)
