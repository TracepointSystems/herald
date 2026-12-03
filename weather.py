"""Open-Meteo weather. Free, no API key."""
import datetime
import os

import requests

LAT = os.getenv("LAT", "13.0827")
LON = os.getenv("LON", "80.2707")


def today():
    """Return (uv_now, uv_max, temp_max) for today; Nones on failure."""
    try:
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={LAT}&longitude={LON}"
            "&hourly=uv_index,temperature_2m&forecast_days=1&timezone=auto"
        )
        data = requests.get(url, timeout=10).json()
        hourly = data["hourly"]
        times = hourly["time"]
        uvs = hourly["uv_index"]
        temps = hourly["temperature_2m"]

        now_hour = datetime.datetime.now().strftime("%Y-%m-%dT%H:00")
        uv_now = uvs[times.index(now_hour)] if now_hour in times else None

        uv_vals = [v for v in uvs if v is not None]
        temp_vals = [v for v in temps if v is not None]
        return (
            uv_now,
            max(uv_vals) if uv_vals else None,
            max(temp_vals) if temp_vals else None,
        )
    except Exception:
        return (None, None, None)
