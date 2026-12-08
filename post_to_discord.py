"""Posts Béo, the weather cat, to a Discord channel through a webhook.

    export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
    python post_to_discord.py Oslo

Without a city, it uses your home city. The first time, it asks where you live
and remembers it in settings.json. Change it any time with:

    python post_to_discord.py --set-home Antwerp

On GitHub Actions the home city comes from the CITY repository variable instead.
"""

import datetime
import json
import os
import sys

import requests

from cat_art import draw_cat_gif
from special import special_day, tip
from weather import CityNotFound, get_weather, pick_outfit, summary

COLORS = {  # side color of the Discord embed per weather
    "sun": 0xFFD746,
    "cloudy": 0x96A5E1,
    "rain": 0x5064AA,
    "snow": 0xAAC3FA,
    "storm": 0x782346,
}


SETTINGS = "settings.json"


def home_city():
    """The city for the daily post: saved in settings.json, or asked the first time."""
    if os.path.exists(SETTINGS):
        with open(SETTINGS) as fh:
            return json.load(fh)["home"]
    if not sys.stdin.isatty():
        sys.exit("No home city yet: run this once by hand, or set the CITY variable.")
    return set_home(input("Where do you live? "))


def set_home(city):
    with open(SETTINGS, "w") as fh:
        json.dump({"home": city.strip()}, fh)
    print(f"home city set to {city.strip()}")
    return city.strip()


def dress_up(w, today):
    """Today's outfit and the extra lines for the message: (extras, lines)."""
    extras = pick_outfit(w)
    lines = [f"*{tip(w, extras, today)}*"]
    special_extras, greeting = special_day(today)
    extras += special_extras
    if greeting:
        lines.insert(0, greeting)
    return extras, lines


def notification(w):
    """The short line your phone notification shows."""
    return f"{w['emoji']} {w['temp']}°C in {w['city']} · {w['description']}"


def make_embed(w, extra_lines=()):
    return {
        "description": "\n\n".join([summary(w), *extra_lines]),
        "color": COLORS.get(w["group"], 0x96A5E1),
        "image": {"url": "attachment://cat.gif"},
        "footer": {"text": "Weather data by Open-Meteo.com"},
    }


def post(webhook_url, w, gif, extra_lines=()):
    payload = {
        "username": "Béo",
        "content": notification(w),
        "embeds": [make_embed(w, extra_lines)],
    }
    r = requests.post(
        webhook_url,
        data={"payload_json": json.dumps(payload)},
        files={"files[0]": ("cat.gif", gif, "image/gif")},
        timeout=30,
    )
    r.raise_for_status()


def main():
    if sys.argv[1:2] == ["--set-home"]:
        set_home(" ".join(sys.argv[2:]))
        return
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        sys.exit("Set DISCORD_WEBHOOK_URL first (Discord: channel settings > Integrations > Webhooks).")
    city = " ".join(sys.argv[1:]) or os.environ.get("CITY") or home_city()
    try:
        w = get_weather(city)
    except CityNotFound as e:
        sys.exit(e)
    extras, lines = dress_up(w, datetime.date.today())
    gif = draw_cat_gif(w["group"], extras)
    post(webhook_url, w, gif, lines)
    print(f"posted the cat for {w['city']} to Discord")


if __name__ == "__main__":
    main()
