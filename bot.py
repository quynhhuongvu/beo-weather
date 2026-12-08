"""Béo as a real Discord bot, with slash commands.

    export DISCORD_TOKEN="your bot token"
    python bot.py

Commands:
    /weather <city>    Béo in that city's weather, right now
    /forecast <city>   the next 3 days, one little Béo per day
    /morning <city>    Béo posts the weather in this channel every morning at 6:00 (admins)
    /morning off       stop the morning post in this server (admins)
    /cat <cat>         pick your own cat for /weather and /forecast (Béo the calico is the default)
    /beo hi            say hi, and Béo says something cute back
    /beo help          everything about Béo, and the settings for this server

Béo's status (under her name in the member list) follows the weather in HOME_CITY.
"""

import asyncio
import datetime
import io
import json
import os
import random
from zoneinfo import ZoneInfo

import discord
from discord import app_commands
from discord.ext import tasks

from cat_art import COATS, draw_cat_gif, draw_forecast_gif
from post_to_discord import COLORS, dress_up, make_embed, notification
from weather import CityNotFound, get_forecast, get_weather, pick_outfit

MORNING_HOUR = int(os.environ.get("MORNING_HOUR", 6))  # the morning post, in each city's own time
HOME_CITY = os.environ.get("HOME_CITY", "Hasselt")  # the city Béo's status follows
DATA_DIR = os.environ.get("DATA_DIR", "data")
SERVERS_FILE = os.path.join(DATA_DIR, "servers.json")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
GITHUB = "https://github.com/quynhhuongvu/beo-weather"

CAT_CHOICES = [app_commands.Choice(name=("béo (calico)" if c == "calico" else c), value=c) for c in COATS]

NAPPING = "(=˘ω˘=)ᶻᶻ béo is napping and can't check the weather right now. try again in a few minutes!"
NOT_FOUND = "(=ᵕ ‸ ᵕ=) béo couldn't find a city called **{city}**."

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


def city_today(w):
    """Today's date in the city itself (it can already be tomorrow in Tokyo)."""
    return datetime.datetime.now(ZoneInfo(w.get("timezone", "UTC"))).date()


def weather_message(city, cat=None):
    """Everything for one weather post: (weather, content, embed, gif bytes). Slow, so run it in a thread."""
    w = get_weather(city)
    extras, lines = dress_up(w, city_today(w))
    gif = draw_cat_gif(w["group"], extras, **(cat or {}))
    return w, notification(w), discord.Embed.from_dict(make_embed(w, lines)), gif


def forecast_message(city, cat=None):
    days = get_forecast(city)
    gif = draw_forecast_gif([(d["group"], pick_outfit(d)) for d in days], **(cat or {}))
    lines = []
    for d in days:
        name = datetime.date.fromisoformat(d["date"]).strftime("%A").lower()
        lines.append(f"{d['emoji']} **{name}**: {d['low']}° to {d['high']}°, "
                     f"{d['description']} · {d['rain_chance']}% rain")
    embed = discord.Embed(
        title=f"béo's forecast for {days[0]['city']} ฅ^•ﻌ•^ฅ",
        description="\n".join(lines),
        color=COLORS.get(days[0]["group"], 0x96A5E1),
    )
    embed.set_image(url="attachment://cat.gif")
    embed.set_footer(text="weather data by Open-Meteo.com")
    return embed, gif


@tree.command(name="weather", description="béo shows the weather in a city")
@app_commands.describe(city="which city? for example: Oslo")
async def weather_command(interaction: discord.Interaction, city: str):
    await interaction.response.defer(thinking=True)  # drawing takes a second
    try:
        _, content, embed, gif = await asyncio.to_thread(weather_message, city, my_cat(interaction.user.id))
    except CityNotFound:
        await interaction.followup.send(NOT_FOUND.format(city=city))
        return
    except Exception as e:  # weather service down, no internet...
        print(f"/{interaction.command.name} {city!r} failed: {e}")
        await interaction.followup.send(NAPPING)
        return
    await interaction.followup.send(content, embed=embed, file=discord.File(io.BytesIO(gif), "cat.gif"))


@tree.command(name="forecast", description="béo shows the next 3 days in a city")
@app_commands.describe(city="which city? for example: Oslo")
async def forecast_command(interaction: discord.Interaction, city: str):
    await interaction.response.defer(thinking=True)
    try:
        embed, gif = await asyncio.to_thread(forecast_message, city, my_cat(interaction.user.id))
    except CityNotFound:
        await interaction.followup.send(NOT_FOUND.format(city=city))
        return
    except Exception as e:  # weather service down, no internet...
        print(f"/{interaction.command.name} {city!r} failed: {e}")
        await interaction.followup.send(NAPPING)
        return
    await interaction.followup.send(embed=embed, file=discord.File(io.BytesIO(gif), "cat.gif"))


# ---------- the morning post, one per server ----------

def load_json(path):
    if not os.path.exists(path):
        return {}
    with open(path) as fh:
        return json.load(fh)


def save_json(path, data):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(path, "w") as fh:
        json.dump(data, fh, indent=2)


def load_servers():
    """{server id: {"city", "channel", "timezone", "cat", "last_post"}}"""
    return load_json(SERVERS_FILE)


def save_servers(servers):
    save_json(SERVERS_FILE, servers)


def my_cat(user_id):
    """The cat someone picked with /cat, as {"coat": ...} (empty = Béo)."""
    return load_json(USERS_FILE).get(str(user_id), {})


def set_my_cat(user_id, coat):
    users = load_json(USERS_FILE)
    users[str(user_id)] = {"coat": coat}
    save_json(USERS_FILE, users)


def morning_due(server, now):
    """Is it time for this server's morning post? now is a UTC datetime.
    Any time in the morning hour counts, so a post isn't skipped if the laptop restarts at 6:20."""
    local = now.astimezone(ZoneInfo(server["timezone"]))
    return local.hour == MORNING_HOUR and server.get("last_post") != local.date().isoformat()


def stop_morning(guild_id):
    """Removes a server's morning post. Returns False if there wasn't one."""
    servers = load_servers()
    if servers.pop(str(guild_id), None) is None:
        return False
    save_servers(servers)
    return True


@tree.command(name="morning", description="béo posts the weather here every morning (type off to stop)")
@app_commands.describe(city="your home city, for example: Hasselt. or off to stop", cat="which cat posts here (béo by default)")
@app_commands.choices(cat=CAT_CHOICES)
@app_commands.default_permissions(manage_guild=True)  # only server admins see this command
@app_commands.guild_only()
async def morning_command(interaction: discord.Interaction, city: str, cat: str = "calico"):
    if city.strip().lower() in ("off", "stop"):
        if stop_morning(interaction.guild_id):
            await interaction.response.send_message("(｡•́︿•̀｡) okay, no more morning posts here. use /morning <city> to bring béo back!")
        else:
            await interaction.response.send_message("béo wasn't posting here in the morning anyway (=^･ω･^=)")
        return
    await interaction.response.defer(thinking=True)
    try:
        w, _, embed, gif = await asyncio.to_thread(weather_message, city, {"coat": cat})
    except CityNotFound:
        await interaction.followup.send(NOT_FOUND.format(city=city))
        return
    except Exception as e:  # weather service down, no internet...
        print(f"/{interaction.command.name} {city!r} failed: {e}")
        await interaction.followup.send(NAPPING)
        return
    servers = load_servers()
    servers[str(interaction.guild_id)] = {
        "city": w["city"],
        "channel": interaction.channel_id,
        "timezone": w["timezone"],
        "cat": cat,
    }
    save_servers(servers)
    await interaction.followup.send(
        f"(ﾉ◕ヮ◕)ﾉ home is now **{w['city']}**! béo will post here every morning at {MORNING_HOUR}:00. this is today:",
        embed=embed, file=discord.File(io.BytesIO(gif), "cat.gif"))


@tasks.loop(minutes=1)
async def morning_posts():
    servers = load_servers()
    now = datetime.datetime.now(datetime.timezone.utc)
    for server_id, server in servers.items():
        if not morning_due(server, now):
            continue
        server["last_post"] = now.astimezone(ZoneInfo(server["timezone"])).date().isoformat()
        save_servers(servers)  # saved first, so a problem can't make Béo post 60 times
        try:
            channel = client.get_channel(server["channel"]) or await client.fetch_channel(server["channel"])
            cat = {"coat": server.get("cat", "calico")}
            _, content, embed, gif = await asyncio.to_thread(weather_message, server["city"], cat)
            await channel.send(content, embed=embed, file=discord.File(io.BytesIO(gif), "cat.gif"))
        except Exception as e:  # one broken server shouldn't stop the others
            print(f"morning post for server {server_id} failed: {e}")


# ---------- pick your own cat ----------

@tree.command(name="cat", description="pick your own cat for /weather and /forecast")
@app_commands.describe(cat="which cat?")
@app_commands.choices(cat=CAT_CHOICES)
async def cat_command(interaction: discord.Interaction, cat: str):
    set_my_cat(interaction.user.id, cat)
    gif = await asyncio.to_thread(draw_cat_gif, "sun", [], cat)
    name = "béo" if cat == "calico" else f"your {cat} cat"
    await interaction.response.send_message(
        f"ฅ^•ﻌ•^ฅ meet {name}! from now on, /weather and /forecast show this cat for you.",
        file=discord.File(io.BytesIO(gif), "cat.gif"), ephemeral=True)


# ---------- /beo help ----------

beo_group = app_commands.Group(name="beo", description="about béo")

def info_embed(server, cat):
    embed = discord.Embed(
        title="béo, the weather cat ₍^. .^₎⟆",
        description=("béo is a little pixel calico cat who dresses up for "
                     "the weather: a nón lá in the sun, an umbrella in the rain, a scarf and beanie when it's cold. "
                     "she also has some surprises (=^･ω･^=)"),
        color=0xFF9EC4,
    )
    embed.add_field(name="commands", inline=False, value=(
        "`/weather <city>` the weather anywhere, right now\n"
        "`/forecast <city>` the next 3 days\n"
        "`/cat` pick your own cat\n"
        "`/morning <city>` a morning post in this channel (admins)\n"
        "`/morning off` stop the morning post (admins)\n"
        "`/beo hi` say hi to béo\n"
        "`/beo help` this page"))
    cats = ", ".join("béo (calico)" if c == "calico" else c for c in COATS)
    embed.add_field(name=f"cats you can pick with /cat ({len(COATS)})", inline=False, value=(
        cats))
    if server:
        home = f"**{server['city']}**, every day at {MORNING_HOUR}:00 in <#{server['channel']}>"
    else:
        home = "not set yet. an admin can use `/morning <city>`."
    embed.add_field(name="morning post here", value=home, inline=False)
    coat = cat.get("coat", "calico")
    embed.add_field(name="your cat", value="béo (calico)" if coat == "calico" else coat, inline=True)
    embed.add_field(name="code", value=f"[béo on GitHub]({GITHUB})", inline=False)
    embed.set_footer(text="weather data by Open-Meteo.com")
    return embed


@beo_group.command(name="help", description="everything about béo")
async def help_command(interaction: discord.Interaction):
    server = load_servers().get(str(interaction.guild_id)) if interaction.guild_id else None
    await interaction.response.send_message(embed=info_embed(server, my_cat(interaction.user.id)))


HELLOS = [
    "meow! (=^･ω･^=)",
    "hi hi! did you drink some water today? (=^‿^=)",
    "*stretches* oh, hello! ฅ^•ﻌ•^ฅ",
    "béo is here! ready to check the sky for you ☼(=^ω^=)",
    "purrrr... (=˘ω˘=)",
    "you again! béo's favorite human (=^･ω･^=)♡",
    "i was napping... but okay, hi (=-ω-=)",
    "*sniffs the air* smells like weather (=･ω･=)",
    "hello! don't forget your umbrella, just in case ヽ(=･ω･=)",
    "mrrp? ₍^. .^₎⟆",
    "*knocks a cup off the table* oh. hi (=ↀωↀ=)",
    "béo says: you're doing great today ✿(=^‿^=)",
    "i counted the clouds today. there were many (=･ω･=)",
    "*rolls over* belly rubs? no, wait, trap (=^ω^=)",
    "good to see you! stay cozy (=˘ω˘=)",
    "hi! if it rains, we stay inside together ヽ｀(=^･ω･^=)",
    "*slow blink* that means i like you (=^-ω-^=)",
    "meow meow! that's cat for hello ฅ^•ﻌ•^ฅ",
]


@beo_group.command(name="hi", description="say hi to béo")
async def hi_command(interaction: discord.Interaction):
    await interaction.response.send_message(random.choice(HELLOS))


tree.add_command(beo_group)


# ---------- live status ----------

STATUS = {
    "sun": "sunbathing ☼(=^‿^=)",
    "cloudy": "watching the clouds (=･ω･=)",
    "rain": "hiding from the rain ヽ｀(=ㅇ﹏ㅇ=)",
    "snow": "catching snowflakes ❅(=^ω^=)",
    "storm": "hiding under the bed ϟ(=ᵒ﹏ᵒ=)",
}


def status_text(w):
    """The little line under Béo's name, like "hiding from the rain ヽ｀(=ㅇ﹏ㅇ=) · 7°C". No city, so it stays private."""
    return STATUS.get(w["group"], "looking outside (=･ω･=)") + f" · {w['temp']}°C"


@tasks.loop(minutes=30)
async def live_status():
    try:
        w = await asyncio.to_thread(get_weather, HOME_CITY)
        await client.change_presence(activity=discord.CustomActivity(name=status_text(w)))
    except Exception as e:
        print(f"couldn't update the status: {e}")


@client.event
async def on_ready():
    await tree.sync()  # tells Discord about the slash commands
    if not morning_posts.is_running():
        morning_posts.start()
    if not live_status.is_running():
        live_status.start()
    print(f"Béo is online as {client.user}")


def main():
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("Set DISCORD_TOKEN first (Discord Developer Portal > your app > Bot > Reset Token).")
    client.run(token)


if __name__ == "__main__":
    main()
