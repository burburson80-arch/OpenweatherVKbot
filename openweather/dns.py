"""Резолвинг IP-адресов OpenWeatherMap через публичные DNS."""

from __future__ import annotations

import re
import socket
import subprocess


def resolve_ips(hostname: str) -> list[str]:
    """
    Собирает IP-адреса хоста через публичные DNS-серверы.

    Нужен, если DNS роутера отдаёт недоступный IP,
    а браузер работает через DoH и получает рабочий адрес.

    Args:
        hostname: Имя хоста (например, api.openweathermap.org).

    Returns:
        Список уникальных IP-адресов.
    """
    ips: list[str] = []
    for dns_server in ("1.1.1.1", "8.8.8.8"):
        try:
            proc = subprocess.run(
                ["nslookup", hostname, dns_server],
                capture_output=True,
                text=True,
                timeout=8,
                creationflags=0x08000000,  # CREATE_NO_WINDOW (Windows)
                check=False,
            )
            addresses = re.findall(r"Address:\s*(\d+\.\d+\.\d+\.\d+)", proc.stdout)
            if len(addresses) >= 2:
                ips.append(addresses[-1])
        except (OSError, subprocess.SubprocessError, ValueError):
            continue

    unique_ips = list(dict.fromkeys(ips))
    if unique_ips:
        return unique_ips

    try:
        return [socket.gethostbyname(hostname)]
    except OSError:
        return []
