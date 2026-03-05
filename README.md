# 🔌 Port Manager

A macOS menu bar app that shows all listening TCP ports and lets you kill processes with a click.

![macOS](https://img.shields.io/badge/macOS-only-blue) ![Python](https://img.shields.io/badge/python-3.8+-green)

## What it does

- Lives in your menu bar as a 🔌 icon
- Shows all actively listening TCP ports with process names
- Recognizes common services (PostgreSQL, Docker, Node.js, Redis, etc.) with icons
- Kill any process with a click (graceful SIGTERM, with SIGKILL fallback)
- Auto-refreshes every 3 seconds

### Menu preview

```
🔌 ▼
├── 🔄  Refresh
├── ──────────
├── 📡  4 active ports
├── ──────────
├── 💚  :3000 (Dev Server)  —  Node.js   [PID 8250]
├── 🐘  :5432 (PostgreSQL)  —  PostgreSQL   [PID 1234]
├── 🐳  :8080 (HTTP Alt)  —  Docker   [PID 5678]
├── 🐍  :8000 (Django/API)  —  Python   [PID 9012]
├── ──────────
├── 🔒  System (protected)
├──     🔹  :631  —  cupsd   [PID 42]
├── ──────────
└── Quit
```

## Install

```bash
pip3 install rumps
python3 port_manager.py
```

## Build as a standalone .app

```bash
pip3 install py2app
python3 setup.py py2app
```

The app will be in `dist/Port Manager.app`. Drag it to `/Applications` and optionally add it to Login Items to auto-start.

## Supported services

| Icon | Service |
|------|---------|
| 🐘 | PostgreSQL, PHP |
| 🐬 | MySQL |
| 🍃 | MongoDB |
| 🔴 | Redis |
| 🐳 | Docker |
| 💚 | Node.js |
| ▲ | Next.js |
| 🐍 | Python, Uvicorn, Gunicorn, Flask |
| 💎 | Ruby |
| ☕ | Java |
| 🌐 | Nginx, Apache, Caddy |
| 💻 | VS Code |
| ⚡ | Electron, Vite |
| 🦕 | Deno |
| 🧅 | Bun |
| 🔵 | Go |

## License

MIT
