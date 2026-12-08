"""Looks up the weather for a city and picks the right outfit for the cat.

Uses Open-Meteo (https://open-meteo.com): free, and no API key needed.

    python weather.py Oslo
"""

import sys

import requests

from cat_art import draw_cat_gif

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather codes -> (sky group, description, kaomoji)
# https://open-meteo.com/en/docs (section "WMO Weather interpretation codes")
WEATHER_CODES = {
    0: ("sun", "clear sky", "☼(=^‿^=)"),
    1: ("sun", "mostly clear", "☼(=^ω^=)"),
    2: ("cloudy", "partly cloudy", "≈(=･ω･=)"),
    3: ("cloudy", "overcast", "≋(=･ω･=)"),
    45: ("cloudy", "fog", "≋(=-ω-=)≋"),
    48: ("cloudy", "freezing fog", "≋(=-ω-=)≋"),
    51: ("rain", "light drizzle", "ヽ(=･ω･=)"),
    53: ("rain", "drizzle", "ヽ｀(=･ω･=)"),
    55: ("rain", "heavy drizzle", "ヽ｀、(=ㅇωㅇ=)"),
    56: ("rain", "freezing drizzle", "ヽ｀、(=ㅇ﹏ㅇ=)"),
    57: ("rain", "freezing drizzle", "ヽ｀、(=ㅇ﹏ㅇ=)"),
    61: ("rain", "light rain", "ヽ｀(=ㅇ﹏ㅇ=)"),
    63: ("rain", "rain", "ヽ｀、ヽ(=ㅇ﹏ㅇ=)"),
    65: ("rain", "heavy rain", "ヽ｀、ヽ｀、(=ᵒ﹏ᵒ=)"),
    66: ("rain", "freezing rain", "ヽ｀、ヽ(=ᵒ﹏ᵒ=)"),
    67: ("rain", "freezing rain", "ヽ｀、ヽ(=ᵒ﹏ᵒ=)"),
    71: ("snow", "light snow", "❅(=^ω^=)"),
    73: ("snow", "snow", "❅(=^ω^=)❅"),
    75: ("snow", "heavy snow", "❅❆(=ᵒωᵒ=)❆❅"),
    77: ("snow", "snow grains", "❅(=･ω･=)"),
    80: ("rain", "rain showers", "ヽ｀、ヽ(=ㅇ﹏ㅇ=)"),
    81: ("rain", "rain showers", "ヽ｀、ヽ(=ㅇ﹏ㅇ=)"),
    82: ("rain", "heavy showers", "ヽ｀、ヽ｀、(=ᵒ﹏ᵒ=)"),
    85: ("snow", "snow showers", "❅(=^ω^=)❅"),
    86: ("snow", "heavy snow showers", "❅❆(=ᵒωᵒ=)❆❅"),
    95: ("storm", "thunderstorm", "ϟ(=ᵒ﹏ᵒ=)ϟ"),
    96: ("storm", "thunderstorm with hail", "ϟ(=ᵒ﹏ᵒ=)ϟ"),
    99: ("storm", "thunderstorm with hail", "ϟ(=ᵒ﹏ᵒ=)ϟ"),
}


class CityNotFound(Exception):
    pass


def find_city(name):
    """City name -> (name, country, latitude, longitude)."""
    r = requests.get(GEOCODE_URL, params={"name": name, "count": 1}, timeout=10)
    r.raise_for_status()
    results = r.json().get("results")
    if not results:
        raise CityNotFound(f"Couldn't find a city called {name!r}")
    c = results[0]
    return c["name"], c.get("country", ""), c["latitude"], c["longitude"]


def get_weather(city):
    """Returns a dict with everything the cat needs to know about today."""
    name, country, lat, lon = find_city(city)
    r = requests.get(FORECAST_URL, params={
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "auto",
        "forecast_days": 1,
    }, timeout=10)
    r.raise_for_status()
    data = r.json()
    current, daily = data["current"], data["daily"]
    group, description, emoji = WEATHER_CODES.get(current["weather_code"], ("cloudy", "unknown", "(=･ω･=)"))
    return {
        "city": name,
        "country": country,
        "temp": round(current["temperature_2m"]),
        "high": round(daily["temperature_2m_max"][0]),
        "low": round(daily["temperature_2m_min"][0]),
        "rain_chance": daily["precipitation_probability_max"][0] or 0,
        "group": group,
        "description": description,
        "emoji": emoji,
        "timezone": data.get("timezone", "UTC"),
    }


def get_forecast(city, days=3):
    """The next few days: a list of dicts like get_weather's, one per day."""
    name, country, lat, lon = find_city(city)
    r = requests.get(FORECAST_URL, params={
        "latitude": lat,
        "longitude": lon,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "auto",
        "forecast_days": days,
    }, timeout=10)
    r.raise_for_status()
    daily = r.json()["daily"]
    forecast = []
    for i, day in enumerate(daily["time"]):
        group, description, emoji = WEATHER_CODES.get(daily["weather_code"][i], ("cloudy", "unknown", "(=･ω･=)"))
        high, low = round(daily["temperature_2m_max"][i]), round(daily["temperature_2m_min"][i])
        forecast.append({
            "date": day,  # "2026-12-09"
            "city": name,
            "country": country,
            "temp": round((high + low) / 2),  # the outfit is picked for the middle of the day
            "high": high,
            "low": low,
            "rain_chance": daily["precipitation_probability_max"][i] or 0,
            "group": group,
            "description": description,
            "emoji": emoji,
        })
    return forecast


def pick_outfit(w):
    """The outfit rules from the README."""
    extras = []
    if w["group"] in ("rain", "storm", "snow") or w["rain_chance"] >= 60:
        extras.append("umbrella")
    if w["temp"] <= 5 or w["group"] == "snow":
        extras.append("scarf")
    if w["temp"] <= 0 or w["group"] == "snow":
        extras.append("hat")
    if w["group"] == "sun" and "hat" not in extras:
        extras.append("nonla")  # Vietnamese conical hat for sunny days
    return extras


def summary(w):
    place = f"{w['city']}, {w['country']}" if w["country"] else w["city"]
    return (f"{w['emoji']} **{place}**: {w['temp']}°C, {w['description']}\n"
            f"High {w['high']}° / low {w['low']}° · {w['rain_chance']}% chance of rain")


def main():
    city = " ".join(sys.argv[1:]) or "Hasselt"
    try:
        w = get_weather(city)
    except CityNotFound as e:
        sys.exit(e)
    extras = pick_outfit(w)
    with open("cat.gif", "wb") as fh:
        fh.write(draw_cat_gif(w["group"], extras))
    print(summary(w).replace("**", ""))
    print("Outfit:", ", ".join(extras) or "nothing, just the cat")
    print("saved cat.gif")


if __name__ == "__main__":
    main()
