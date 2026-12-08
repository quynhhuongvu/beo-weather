# 🐱 Béo, the weather cat

![tests](https://github.com/quynhhuongvu/beo-weather/actions/workflows/tests.yml/badge.svg)

Béo is a little animated pixel calico cat (the name is Vietnamese for "chubby") who dresses up for today's weather and posts herself to Discord every morning.

![All outfits](examples/beo.gif)

## Outfits

| Weather | Béo wears |
|---|---|
| ☀️ Sunny | a nón lá (Vietnamese conical hat) |
| 🌧️ Rain, snow, storm, or 60%+ chance of rain | umbrella |
| 🧣 5° or colder | scarf |
| 🥶 0° or colder, or snow | scarf + beanie |

Béo sits in front of Vietnamese rice terraces. She, the scenery and everything she wears are drawn in code: each sprite is a grid of letters, and every letter is a color.
Every picture is a short GIF: Béo blinks and wags her tail, rain and snow fall, the sun twinkles and lightning flashes.

## Try it

```bash
pip install -r requirements.txt
python preview.py              # draws every outfit into examples/beo.gif
pip install pytest && pytest   # runs the tests (no internet needed)
python weather.py Oslo         # real weather for Oslo, saves cat.gif
```

Weather comes from [Open-Meteo](https://open-meteo.com): free, and no API key needed.

## Post it to Discord

1. In Discord, open your channel's settings → **Integrations** → **Webhooks** → **New Webhook**, and copy the webhook URL.
2. Run:

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
python post_to_discord.py Oslo    # post Béo for Oslo
python post_to_discord.py         # post Béo for your home city
```

The first time you run it without a city, it asks where you live and remembers it.
Change it any time with `python post_to_discord.py --set-home Antwerp`.

Works for any city in the world.

Keep the webhook URL secret: anyone who has it can post in your channel.

## Every morning, automatically

A GitHub Actions workflow (`.github/workflows/daily-cat.yml`) posts Béo every day at 6:00 Belgian time, in summer and winter. No server needed. The message starts with a short line like `🌧️ 3°C in Hasselt · rain`, so your phone notification already tells you the temperature.

1. In the repo, go to **Settings → Secrets and variables → Actions**.
2. Under **Secrets**, add `DISCORD_WEBHOOK_URL` with your webhook URL.
3. Under **Variables**, add `CITY` with your home city, like `Hasselt` (default is Hasselt). Change it there whenever you move.
4. Test it right away: **Actions → Daily weather cat → Run workflow**. You can type another city there to get the cat for that city once, without changing your home city.

## Surprises 🎁

Béo has a special look for every month of the year and for holidays like Tết and Christmas. What she wears is a surprise, so wait and see!

Every message also ends with a cute tip that fits the weather, like "Don't forget your umbrella today ☔".

## Roadmap

- [x] Pixel cat + outfits
- [x] Animated GIF
- [x] Real weather for any city (Open-Meteo)
- [x] Post the cat to Discord with a webhook
- [x] Post every morning with GitHub Actions
- [x] Automatic checks: tests run on GitHub on every upload
- [ ] `/weather <city>` command: a bot on a cloud server, in Docker
