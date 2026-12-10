# 🐱 béo, the weather cat

![tests](https://github.com/quynhhuongvu/beo-weather/actions/workflows/tests.yml/badge.svg)

béo is a little animated pixel calico cat who dresses up for today's weather and posts herself to Discord every morning.

There are two ways to run her:

- **béo bot** (Docker, on your own computer): slash commands like `/weather Oslo`, a morning post for every server, and a status that follows the weather.
- **béo webhook** (GitHub Actions, no server needed): one morning post in one channel.

![All outfits](examples/beo.gif)

## Outfits

| Weather | béo wears |
|---|---|
| ☀️ Sunny | a nón lá (Vietnamese conical hat) |
| 🌧️ Rain, snow, storm, or 60%+ chance of rain | umbrella |
| 🧣 5° or colder | scarf |
| 🥶 0° or colder, or snow | scarf + beanie |

béo sits in front of Vietnamese rice terraces. She, the scenery and everything she wears are drawn in code: each sprite is a grid of letters, and every letter is a color.
Every picture is a short GIF: béo blinks and wags her tail, rain and snow fall, the sun twinkles and lightning flashes.

## Try it

```bash
pip install -r requirements.txt
python preview.py              # draws every outfit into examples/beo.gif
pip install pytest && pytest   # runs the tests (no internet needed)
python weather.py Oslo         # real weather for Oslo, saves cat.gif
```

Weather comes from [Open-Meteo](https://open-meteo.com): free, and no API key needed.

## béo bot 🤖

| Command | What béo does |
|---|---|
| `/weather <city>` | shows the weather in any city, right now |
| `/forecast <city>` | the next 3 days, one little béo per day |
| `/cat <cat>` | pick your own cat for `/weather` and `/forecast` |
| `/morning <city>` | posts the weather in this channel every morning at 6:00 (in that city's time). Admins only |
| `/morning off` | stops the morning post in this server. Admins only |
| `/beo hi` | say hi, and béo says something cute back |
| `/beo help` | everything about béo, and this server's settings |

béo is the main weather cat, but everyone can pick their own with `/cat`, and admins can pick the cat for the morning post in `/morning`:

![All the cats](examples/cats.gif)

| | | | |
|---|---|---|---|
| béo (calico) | White | Grey | Black |
| Ginger | Cream | Brown | Russian blue |
| Grey tabby | Orange tabby | Siamese | Tuxedo |
| Cow | Tortie | Pink | Lavender |

The table is in the same order as the picture.

Her status under her name follows the weather in your home city (`HOME_CITY`), like `hiding from the rain ヽ｀(=ㅇ﹏ㅇ=) · 7°C`. The city itself isn't shown.
Every server can pick its own home city, so friends anywhere in the world can invite her.

### Make the bot in Discord

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications) → **New Application** → name it béo.
2. Under **Bot**, press **Reset Token** and copy the token. Keep it secret!
3. Under **OAuth2 → URL Generator**, tick `bot` and `applications.commands`, then under bot permissions tick **Send Messages**, **Embed Links** and **Attach Files**. Open the URL at the bottom to invite béo to your server.

### Run it with Docker

```bash
git clone https://github.com/quynhhuongvu/beo-weather.git
cd beo-weather
cp .env.example .env        # then put your token in .env
docker compose up -d        # béo is online!
docker compose logs -f      # see what she's doing
```

`restart: unless-stopped` makes béo start again by herself after a crash or when the computer reboots.
The cities from `/morning` are saved in `data/servers.json`, so they survive restarts.

To update béo later: `git pull && docker compose up -d --build`.

Without Docker: `pip install -r requirements.txt`, then `DISCORD_TOKEN=... python bot.py`.

## béo webhook 🪝 (no server needed)

If you can't run the bot, béo can still post every morning through a webhook and GitHub Actions.
If you use the bot, turn this off in **Actions → Daily weather cat → ⋯ → Disable workflow**, so you don't get two morning posts.

### Post it to Discord

1. In Discord, open your channel's settings → **Integrations** → **Webhooks** → **New Webhook**, and copy the webhook URL.
2. Run:

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
python post_to_discord.py Oslo    # post béo for Oslo
python post_to_discord.py         # post béo for your home city
```

The first time you run it without a city, it asks where you live and remembers it.
Change it any time with `python post_to_discord.py --set-home Antwerp`.

Works for any city in the world.

Keep the webhook URL secret: anyone who has it can post in your channel.

### Every morning, automatically

A GitHub Actions workflow (`.github/workflows/daily-cat.yml`) posts béo every day at 6:00 Belgian time, in summer and winter. No server needed. The message starts with a short line like `🌧️ 3°C in Hasselt · rain`, so your phone notification already tells you the temperature.

1. In the repo, go to **Settings → Secrets and variables → Actions**.
2. Under **Secrets**, add `DISCORD_WEBHOOK_URL` with your webhook URL.
3. Under **Variables**, add `CITY` with your home city, like `Hasselt` (default is Hasselt). Change it there whenever you move.
4. Test it right away: **Actions → Daily weather cat → Run workflow**. You can type another city there to get the cat for that city once, without changing your home city.

## Surprises 🎁

béo has a special look for every month of the year and for holidays like Tết and Christmas. What she wears is a surprise, so wait and see!

Every message also ends with a cute tip that fits the weather, like "don't forget your umbrella today ヽ｀(=･ω･=)".

## Roadmap

- [x] Pixel cat + outfits
- [x] Animated GIF
- [x] Real weather for any city (Open-Meteo)
- [x] Post the cat to Discord with a webhook
- [x] Post every morning with GitHub Actions
- [x] Automatic checks: tests run on GitHub on every upload
- [x] béo bot: `/weather`, `/forecast`, `/morning` and a live weather status
- [x] Run the bot with Docker
- [x] Pick your own cat with `/cat`, and `/beo help`
