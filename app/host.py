import os
import re
import shlex
from pathlib import Path

HOST = Path(os.getenv("HOST_ROOT", "/"))
DOCKER_SCOPE = re.compile(r"docker-[0-9a-f]{64}\.scope")


def host_identity(root=HOST / "etc"):
    try:
        hostname = (root / "hostname").read_text().strip() or None
    except (OSError, UnicodeError):
        hostname = None

    try:
        release = {}
        for line in (root / "os-release").read_text().splitlines():
            key, _, value = line.partition("=")
            if key in {"NAME", "VERSION_ID", "PRETTY_NAME"}:
                release[key] = " ".join(shlex.split(value))
        name = release.get("NAME")
        if name:
            name = f"{name} {release.get('VERSION_ID', '')}".strip()
        return name or release.get("PRETTY_NAME"), hostname
    except (OSError, UnicodeError, ValueError):
        return None, hostname


def running_containers(root=HOST / "sys/fs/cgroup"):
    """Count active Docker scopes on a systemd host with cgroup v2."""
    try:
        if not (root / "cgroup.controllers").is_file():
            return None
        system = root / "system.slice"
        scopes = [p for p in system.iterdir() if DOCKER_SCOPE.fullmatch(p.name)]
        if not scopes and not (system / "docker.service").is_dir():
            return None

        count = 0
        for scope in scopes:
            try:
                events = (scope / "cgroup.events").read_text()
            except FileNotFoundError:
                if scope.exists():
                    return None
                continue  # Container exited while we were reading the list.
            state = dict(line.split() for line in events.splitlines())
            if state["populated"] == "1" and state["frozen"] == "0":
                count += 1
        return count
    except (OSError, ValueError, KeyError):
        return None
