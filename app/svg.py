from html import escape


# Monochrome 12 px symbols drawn on a 24-unit grid.
OS_ICONS = {
    "debian": """<path d="M12 24C-2 17 0 1 13 1c12 0 13 17 2 17-8 0-9-11-2-11
        6 0 6 8 1 8-3 0-4-4-1-5-2 2 0 4 2 3 3-2 0-6-3-4-4 3 0 9 5 6
        6-4 3-13-5-11C3 6 4 18 12 24Z"/>""",
    "ubuntu": """<circle cx="12" cy="12" r="7.5" fill="none" stroke="#8b949e" stroke-width="4"/>
        <g stroke="#161b22" stroke-width="1.5">
          <path d="M12 12h12M12 12 6 1M12 12 6 23" fill="none"/>
          <circle cx="3" cy="12" r="3"/><circle cx="16.5" cy="4.2" r="3"/>
          <circle cx="16.5" cy="19.8" r="3"/>
        </g>""",
    "arch": '<path d="M12 1 1 23l8-5q3-10 6 0l8 5Z"/>',
    "fedora": """<path d="M1 23V12a11 11 0 1 1 11 11Z"/>
        <path d="M18 7q-6-4-6 3v5a3 3 0 1 1-3-3h7" stroke="#161b22" stroke-width="2.5" fill="none"/>""",
    "default": """<path d="M2 3h20v14H2zM12 17v4M6 21h12" stroke="#8b949e" fill="none" stroke-width="2"/>""",
}


def label(value, limit):
    value = " ".join((value or "—").split())
    return escape(value if len(value) <= limit else value[:limit - 1] + "…")


def get_status_color(value, warn=70, crit=85):
    if value < warn: return "#2ecc71"
    if value < crit: return "#f1c40f"
    return "#e74c3c"

def render_svg(metrics: dict) -> str:
    cpu = metrics["cpu"]["percent"]
    ram = metrics["ram"]["percent"]
    temp = metrics["temperature"]["cpu_avg"] or 0
    temp_color = get_status_color(temp, 55, 75)
    uptime = metrics["uptime_human"]

    os_name = metrics.get("os") or ""
    distro = os_name.strip().partition(" ")[0].lower()
    os_icon = OS_ICONS.get(distro, OS_ICONS["default"])
    hostname = label(metrics.get("hostname"), 14)
    # Leave space for the centered hostname when both labels are long.
    limit = 15 if len(metrics.get("hostname") or "") > 11 else 17
    host_os = label(os_name.replace("Debian GNU/Linux", "Debian", 1), limit)
    running = metrics.get("docker", {}).get("running")
    docker = running if running is not None else "—"

    # Reserve one monospace cell per digit to keep the icon beside the label.
    icon_x = 440 - 17 - 7 * len(f"Docker: {docker}")

    font_stack = "Consolas, 'Liberation Mono', Menlo, Courier, monospace"

    return f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="460" height="112" viewBox="0 0 460 112">
      <style>
        text {{ 
            font-family: {font_stack}; 
        }}
      </style>
      
      <rect width="460" height="112" rx="12" fill="#161b22" stroke="#30363d" stroke-width="2"/>
      
      <g id="os-icon" transform="translate(44, 10) scale(0.5)" fill="#8b949e" aria-hidden="true">{os_icon}</g>
      <text x="20" y="20" fill="#8b949e" font-size="11">OS: <tspan x="60">{host_os}</tspan></text>
      <text x="230" y="20" text-anchor="middle" fill="#8b949e" font-size="14" font-weight="bold">{hostname}</text>
      <g id="docker-icon" transform="translate({icon_x}, 11) scale(0.625)" fill="#8b949e" aria-hidden="true">
        <path d="M10 0h2.5v2.5H10z M4 3h2.5v2.5H4z M7 3h2.5v2.5H7z M10 3h2.5v2.5H10z
                 M1 6h2.5v2.5H1z M4 6h2.5v2.5H4z M7 6h2.5v2.5H7z M10 6h2.5v2.5H10z M13 6h2.5v2.5H13z"/>
        <path d="M0 9h15.5q2 0 3-1.1Q17 6 18 3.5q2.5 1.1 2.8 3.3Q22 6.4 24 7q-1 2.6-4.4 2.6
                 Q17 16 8.5 16Q.7 16 0 9Z"/>
      </g>
      <text x="440" y="20" text-anchor="end" fill="#8b949e" font-size="11"><title>Running Docker containers</title>Docker: {docker}</text>
      <g transform="translate(0, 22)">
      <circle cx="25" cy="30" r="4" fill="#2ecc71">
        <animate attributeName="opacity" values="1;0.4;1" dur="2s" repeatCount="indefinite" />
      </circle>
      <text x="40" y="35" fill="#8b949e" font-size="13">uptime:</text>
      <text x="95" y="35" fill="#2ecc71" font-size="13" font-weight="bold">{uptime}</text>

      <text x="20" y="65" fill="#8b949e" font-size="13">🌡 temp:</text>
      <text x="95" y="65" fill="{temp_color}" font-size="13" font-weight="bold"> {temp}°C</text>

      <line x1="220" y1="20" x2="220" y2="70" stroke="#30363d" stroke-width="1"/>

      <text x="240" y="35" fill="#8b949e" font-size="13">⏲ CPU</text>
      <rect x="290" y="26" width="100" height="10" rx="5" fill="#30363d"/>
      <rect x="290" y="26" width="{max(0, cpu)}" height="10" rx="5" fill="{get_status_color(cpu)}"/>
      <text x="392" y="35" fill="{get_status_color(cpu)}" font-size="12">{cpu}%</text>

      <text x="240" y="65" fill="#8b949e" font-size="13">⏲ RAM</text>
      <rect x="290" y="56" width="100" height="10" rx="5" fill="#30363d"/>
      <rect x="290" y="56" width="{max(0, ram)}" height="10" rx="5" fill="{get_status_color(ram)}"/>
      <text x="392" y="65" fill="{get_status_color(ram)}" font-size="12">{ram}%</text>
      </g>
    </svg>
    """
