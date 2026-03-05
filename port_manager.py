#!/usr/bin/env python3
"""Port Manager — macOS menu bar app to view and kill processes listening on TCP ports."""

import subprocess
import re
import rumps


# Known service icons and friendly names
SERVICE_MAP = {
    # Databases
    "postgres":   ("🐘", "PostgreSQL"),
    "mysqld":     ("🐬", "MySQL"),
    "mongod":     ("🍃", "MongoDB"),
    "redis-ser":  ("🔴", "Redis"),
    "redis-server": ("🔴", "Redis"),
    # Docker
    "com.docke":  ("🐳", "Docker"),
    "docker":     ("🐳", "Docker"),
    "vpnkit":     ("🐳", "Docker VPN"),
    # Web / Dev servers
    "node":       ("💚", "Node.js"),
    "next-serv":  ("▲",  "Next.js"),
    "python":     ("🐍", "Python"),
    "python3":    ("🐍", "Python"),
    "uvicorn":    ("🐍", "Uvicorn"),
    "gunicorn":   ("🐍", "Gunicorn"),
    "flask":      ("🐍", "Flask"),
    "ruby":       ("💎", "Ruby"),
    "rails":      ("🛤️",  "Rails"),
    "java":       ("☕", "Java"),
    "nginx":      ("🌐", "Nginx"),
    "httpd":      ("🌐", "Apache"),
    "caddy":      ("🌐", "Caddy"),
    # Misc dev tools
    "code-helpe": ("💻", "VS Code"),
    "Electron":   ("⚡", "Electron"),
    "webpack":    ("📦", "Webpack"),
    "vite":       ("⚡", "Vite"),
    "esbuild":    ("📦", "esbuild"),
    "hugo":       ("📝", "Hugo"),
    "php":        ("🐘", "PHP"),
    "deno":       ("🦕", "Deno"),
    "bun":        ("🧅", "Bun"),
    "go":         ("🔵", "Go"),
}

# Well-known default ports
PORT_HINTS = {
    80: "HTTP",
    443: "HTTPS",
    3000: "Dev Server",
    3001: "Dev Server",
    4200: "Angular",
    5000: "Flask/API",
    5173: "Vite",
    5432: "PostgreSQL",
    5433: "PostgreSQL",
    3306: "MySQL",
    6379: "Redis",
    8080: "HTTP Alt",
    8000: "Django/API",
    8443: "HTTPS Alt",
    8888: "Jupyter",
    9000: "PHP-FPM",
    9090: "Prometheus",
    27017: "MongoDB",
}

# Processes that should never be killed
PROTECTED_PIDS = 100  # skip PID < 100


def get_listening_ports():
    """Run lsof to discover all listening TCP ports."""
    try:
        result = subprocess.run(
            ["lsof", "-iTCP", "-sTCP:LISTEN", "-nP"],
            capture_output=True, text=True, timeout=5
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []

    entries = []
    for line in result.stdout.strip().splitlines()[1:]:
        parts = re.split(r"\s+", line)
        if len(parts) < 9:
            continue
        name = parts[0]
        pid = int(parts[1])
        addr = parts[8]
        match = re.search(r":(\d+)$", addr)
        if not match:
            continue
        port = int(match.group(1))
        entries.append({"name": name, "pid": pid, "port": port})
    return entries


def group_by_pid(entries):
    """Group port entries by PID, merging their ports."""
    groups = {}
    for e in entries:
        pid = e["pid"]
        if pid not in groups:
            groups[pid] = {"name": e["name"], "pid": pid, "ports": []}
        if e["port"] not in groups[pid]["ports"]:
            groups[pid]["ports"].append(e["port"])
    for g in groups.values():
        g["ports"].sort()
    return sorted(groups.values(), key=lambda g: g["ports"][0])


def lookup_service(proc_name):
    """Match process name to a known service icon and friendly name."""
    lower = proc_name.lower()
    for key, (icon, friendly) in SERVICE_MAP.items():
        if lower.startswith(key.lower()):
            return icon, friendly
    return "🔹", proc_name


def port_hint(port):
    """Return a hint string for well-known ports."""
    return PORT_HINTS.get(port, "")


def kill_process(pid):
    try:
        subprocess.run(["kill", str(pid)], check=True, timeout=3)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False


def force_kill_process(pid):
    try:
        subprocess.run(["kill", "-9", str(pid)], check=True, timeout=3)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False


class PortManagerApp(rumps.App):
    def __init__(self):
        super().__init__("Port Manager", title="🔌")
        # Auto-refresh every 3 seconds so the menu is always fresh when opened
        self.timer = rumps.Timer(self.refresh, 3)
        self.timer.start()

    def refresh(self, _):
        """Rebuild the menu with current listening ports."""
        self.menu.clear()
        self.menu.add(rumps.MenuItem("🔄  Refresh", callback=self.refresh))
        self.menu.add(None)  # separator

        entries = get_listening_ports()
        groups = group_by_pid(entries)

        if not groups:
            item = rumps.MenuItem("  😴  No listening ports")
            item.set_callback(None)
            self.menu.add(item)
            return

        # Separate into categories
        killable = []
        system = []
        for g in groups:
            if g["pid"] < PROTECTED_PIDS:
                system.append(g)
            else:
                killable.append(g)

        # --- Header with count ---
        count = len(killable)
        header = rumps.MenuItem(f"  📡  {count} active port{'s' if count != 1 else ''}")
        header.set_callback(None)
        self.menu.add(header)
        self.menu.add(None)

        # --- Killable processes ---
        for group in killable:
            pid = group["pid"]
            proc_name = group["name"]
            icon, friendly = lookup_service(proc_name)

            ports_parts = []
            for p in group["ports"]:
                hint = port_hint(p)
                if hint:
                    ports_parts.append(f":{p} ({hint})")
                else:
                    ports_parts.append(f":{p}")
            ports_str = "  ".join(ports_parts)

            label = f"  {icon}  {ports_str}  —  {friendly}   [PID {pid}]"
            self.menu.add(rumps.MenuItem(label, callback=self.on_port_click))

        # --- System processes (non-killable) ---
        if system:
            self.menu.add(None)
            sys_hdr = rumps.MenuItem("  🔒  System (protected)")
            sys_hdr.set_callback(None)
            self.menu.add(sys_hdr)

            for group in system:
                pid = group["pid"]
                proc_name = group["name"]
                icon, friendly = lookup_service(proc_name)
                ports_str = "  ".join(f":{p}" for p in group["ports"])
                label = f"    {icon}  {ports_str}  —  {friendly}   [PID {pid}]"
                item = rumps.MenuItem(label)
                item.set_callback(None)
                self.menu.add(item)

        self.menu.add(None)  # separator before Quit

    def on_port_click(self, sender):
        """Handle clicking a port menu item — confirm and kill."""
        match = re.search(r"\[PID\s+(\d+)\]", sender.title)
        if not match:
            return
        pid = int(match.group(1))

        # Extract friendly name
        name_match = re.search(r"—\s+(.+?)\s+\[PID", sender.title)
        proc_name = name_match.group(1).strip() if name_match else "unknown"

        # Extract ports
        ports_match = re.findall(r":(\d+)", sender.title)
        ports_display = ", ".join(f":{p}" for p in ports_match)

        resp = rumps.alert(
            title=f"Kill {proc_name}?",
            message=(
                f"Process: {proc_name}\n"
                f"PID: {pid}\n"
                f"Ports: {ports_display}\n\n"
                f"This will send SIGTERM to gracefully stop the process."
            ),
            ok="Kill",
            cancel="Cancel",
        )
        if resp != 1:
            return

        if kill_process(pid):
            rumps.notification(
                "Port Manager",
                f"Killed {proc_name}",
                f"PID {pid} on {ports_display} has been terminated.",
            )
        else:
            resp2 = rumps.alert(
                title=f"{proc_name} didn't stop gracefully",
                message=(
                    f"PID {pid} didn't respond to SIGTERM.\n\n"
                    f"Force kill with SIGKILL? (may cause data loss)"
                ),
                ok="Force Kill",
                cancel="Cancel",
            )
            if resp2 == 1:
                if force_kill_process(pid):
                    rumps.notification(
                        "Port Manager",
                        f"Force killed {proc_name}",
                        f"PID {pid} has been force terminated.",
                    )
                else:
                    rumps.notification(
                        "Port Manager",
                        "Failed",
                        f"Could not kill PID {pid}. Try running with sudo.",
                    )

        self.refresh(None)


if __name__ == "__main__":
    PortManagerApp().run()
