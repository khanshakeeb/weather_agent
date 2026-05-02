import httpx
from langchain_core.tools import tool

_GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
_WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# WMO Weather interpretation codes → human-readable description
_WMO_CODES: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Icy fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Slight showers", 81: "Moderate showers", 82: "Violent showers",
    85: "Slight snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail",
}


def _geocode(location: str) -> tuple[float, float, str]:
    """Return (latitude, longitude, display_name) for a location string."""
    resp = httpx.get(
        _GEOCODING_URL,
        params={"name": location, "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        raise ValueError(f"Location not found: {location!r}")
    r = results[0]
    display = ", ".join(filter(None, [r.get("name"), r.get("admin1"), r.get("country")]))
    return r["latitude"], r["longitude"], display


def _fetch_weather(lat: float, lon: float) -> dict:
    """Fetch current weather and a 3-day daily summary from Open-Meteo."""
    resp = httpx.get(
        _WEATHER_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": ",".join([
                "temperature_2m",
                "relative_humidity_2m",
                "apparent_temperature",
                "precipitation",
                "weather_code",
                "wind_speed_10m",
                "wind_direction_10m",
            ]),
            "daily": ",".join([
                "weather_code",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
            ]),
            "timezone": "auto",
            "forecast_days": 3,
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def _format_weather(data: dict, display_name: str) -> str:
    cur = data["current"]
    daily = data["daily"]

    condition = _WMO_CODES.get(cur["weather_code"], f"Code {cur['weather_code']}")
    lines = [
        f"Weather for {display_name}",
        f"  Condition   : {condition}",
        f"  Temperature : {cur['temperature_2m']} °C  (feels like {cur['apparent_temperature']} °C)",
        f"  Humidity    : {cur['relative_humidity_2m']} %",
        f"  Wind        : {cur['wind_speed_10m']} km/h at {cur['wind_direction_10m']}°",
        f"  Precipitation: {cur['precipitation']} mm",
        "",
        "3-day forecast:",
    ]
    for i, date in enumerate(daily["time"]):
        day_condition = _WMO_CODES.get(daily["weather_code"][i], f"Code {daily['weather_code'][i]}")
        lines.append(
            f"  {date}  {day_condition:30s}  "
            f"High {daily['temperature_2m_max'][i]} °C / Low {daily['temperature_2m_min'][i]} °C  "
            f"Precip {daily['precipitation_sum'][i]} mm"
        )
    return "\n".join(lines)


@tool
def search(query: str) -> str:
    """Get current weather and a 3-day forecast for a location.

    Args:
        query: A city or location name, e.g. "London", "New York", "Tokyo, Japan".
    """
    try:
        lat, lon, display_name = _geocode(query)
        weather_data = _fetch_weather(lat, lon)
        return _format_weather(weather_data, display_name)
    except ValueError as e:
        return str(e)
    except httpx.HTTPError as e:
        return f"Weather API error: {e}"
