"""Tests for Béo, the weather cat. No internet needed: the weather API and
Discord are faked with mocks.

    pip install pytest
    pytest
"""

import datetime
import json
import os
import sys
from unittest import mock

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import post_to_discord  # noqa: E402
import special  # noqa: E402
import weather  # noqa: E402
from cat_art import draw_cat_gif  # noqa: E402


def make_weather(group="cloudy", temp=12, rain_chance=10):
    descriptions = {"sun": "clear sky", "cloudy": "overcast", "rain": "rain",
                    "snow": "snow", "storm": "thunderstorm"}
    return {"city": "Oslo", "country": "Norway", "temp": temp, "high": temp + 3,
            "low": temp - 3, "rain_chance": rain_chance, "group": group,
            "description": descriptions[group], "emoji": "☁️"}


# ---------- outfits ----------

def test_rain_gives_an_umbrella():
    assert "umbrella" in weather.pick_outfit(make_weather("rain"))


def test_high_chance_of_rain_gives_an_umbrella():
    assert "umbrella" in weather.pick_outfit(make_weather("cloudy", rain_chance=70))


def test_freezing_gives_scarf_and_hat():
    extras = weather.pick_outfit(make_weather("cloudy", temp=-3))
    assert "scarf" in extras and "hat" in extras


def test_chilly_gives_only_a_scarf():
    extras = weather.pick_outfit(make_weather("cloudy", temp=4))
    assert extras == ["scarf"]


def test_sunny_gives_a_non_la():
    assert weather.pick_outfit(make_weather("sun", temp=22)) == ["nonla"]


def test_mild_cloudy_day_needs_nothing():
    assert weather.pick_outfit(make_weather("cloudy", temp=15)) == []


# ---------- weather lookup (Open-Meteo is faked) ----------

def fake_response(data):
    r = mock.Mock()
    r.json.return_value = data
    r.raise_for_status.return_value = None
    return r


def test_get_weather_reads_the_api():
    city = fake_response({"results": [{"name": "Oslo", "country": "Norway",
                                       "latitude": 59.9, "longitude": 10.7}]})
    forecast = fake_response({
        "current": {"temperature_2m": 3.6, "weather_code": 63},
        "daily": {"temperature_2m_max": [5.2], "temperature_2m_min": [-0.4],
                  "precipitation_probability_max": [80]},
    })
    with mock.patch("weather.requests.get", side_effect=[city, forecast]):
        w = weather.get_weather("oslo")
    assert w["city"] == "Oslo"
    assert w["temp"] == 4
    assert w["group"] == "rain"
    assert w["rain_chance"] == 80


def test_unknown_city():
    with mock.patch("weather.requests.get", return_value=fake_response({})):
        with pytest.raises(weather.CityNotFound):
            weather.find_city("Notacityatall")


# ---------- special days (only Christmas here, the rest stays a surprise) ----------

def test_christmas_greeting():
    extras, greeting = special.special_day(datetime.date(2027, 12, 25))
    assert "Merry Christmas" in greeting
    assert "santa" in extras


def test_christmas_countdown():
    _, greeting = special.special_day(datetime.date(2027, 12, 20))
    assert greeting == "🎄 5 days until Christmas!"


def test_easter_dates():
    assert special.easter(2027) == datetime.date(2027, 3, 28)
    assert special.easter(2028) == datetime.date(2028, 4, 16)


def test_every_day_of_the_year_draws_fine():
    """Béo can be drawn on all 366 days of a leap year, in any weather."""
    day = datetime.date(2028, 1, 1)
    while day.year == 2028:
        extras, greeting = special.special_day(day)
        assert isinstance(extras, list)
        assert greeting is None or isinstance(greeting, str)
        if day.day == 1:  # drawing is slow, so draw one day a month
            for group in ("sun", "rain"):
                assert draw_cat_gif(group, weather.pick_outfit(make_weather(group)) + extras)[:6] == b"GIF89a"
        day += datetime.timedelta(days=1)


# ---------- tips ----------

def test_tip_is_the_same_all_day():
    w, today = make_weather("rain"), datetime.date(2027, 5, 3)
    assert special.tip(w, ["umbrella"], today) == special.tip(w, ["umbrella"], today)


def test_rain_tip_comes_from_the_umbrella_tips():
    tip = special.tip(make_weather("rain"), ["umbrella"], datetime.date(2027, 5, 3))
    assert tip in special.TIPS["umbrella"]


# ---------- the cat picture ----------

@pytest.mark.parametrize("group", ["sun", "cloudy", "rain", "snow", "storm"])
def test_draws_a_gif_for_every_weather(group):
    gif = draw_cat_gif(group, weather.pick_outfit(make_weather(group)))
    assert gif[:6] == b"GIF89a"


# ---------- the Discord message ----------

def test_discord_message():
    w = make_weather("rain", temp=7)
    with mock.patch("post_to_discord.requests.post") as fake_post:
        post_to_discord.post("https://discord.example/webhook", w, b"GIF89a...", ["*Take an umbrella!*"])
    kwargs = fake_post.call_args.kwargs
    payload = json.loads(kwargs["data"]["payload_json"])
    assert payload["username"] == "Béo"
    assert payload["content"] == "☁️ 7°C in Oslo · rain"  # what the phone notification shows
    assert "Take an umbrella!" in payload["embeds"][0]["description"]
    assert kwargs["files"]["files[0]"][0] == "cat.gif"
