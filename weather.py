"""Open-Meteo weather. Free, no API key."""
import os

import requests

LAT = os.getenv("LAT", "13.0827")
LON = os.getenv("LON", "80.2707")


def today():
    """Return (max_uv, max_temp_c) for today, or (None, None) on failure."""
    try:
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={LAT}&longitude={LON}"
            "&hourly=uv_index,temperature_2m&forecast_days=1&timezone=auto"
        )
        data = requests.get(url, timeout=10).json()
        hourly = data["hourly"]
        uvs = [v for v in hourly["uv_index"] if v is not None]
        temps = [v for v in hourly["temperature_2m"] if v is not None]
        return (max(uvs) if uvs else None, max(temps) if temps else None)
    except Exception:
        return (None, None)
