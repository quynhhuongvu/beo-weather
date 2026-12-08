"""Special days and cute tips for Béo's morning message."""

import datetime
import random

# Tet (Vietnamese Lunar New Year) moves every year, so the dates are listed here.
TET = {
    2027: datetime.date(2027, 2, 6),
    2028: datetime.date(2028, 1, 26),
    2029: datetime.date(2029, 2, 13),
    2030: datetime.date(2030, 2, 3),
}


# Tet Trung Thu (Mid-Autumn Festival) also follows the moon calendar.
TRUNG_THU = {
    2027: datetime.date(2027, 9, 15),
    2028: datetime.date(2028, 10, 3),
    2029: datetime.date(2029, 9, 22),
    2030: datetime.date(2030, 9, 12),
}


def easter(year):
    """Easter Sunday (the 'anonymous Gregorian' calculation)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return datetime.date(year, month, day + 1)


def special_day(today):
    """Returns (extras for the cat, greeting) for today. Every month has its own look."""
    day, month = today.day, today.month

    # holidays that move every year
    tet = TET.get(today.year)
    if tet and -1 <= (today - tet).days <= 3:  # Tet eve + the first 3 days
        return ["tet"], "(ﾉ◕ヮ◕)ﾉ･ﾟ✧ chúc mừng năm mới! happy tết from béo ✿"
    moon = TRUNG_THU.get(today.year)
    if moon and -6 <= (today - moon).days <= 0:  # the week before the full moon
        return ["starlantern", "mooncake"], "(=^･ω･^=) happy tết trung thu! ☾" if today == moon else None
    sunday = easter(today.year)
    if -3 <= (today - sunday).days <= 1:
        return ["bunny", "eggs"], "(=^‿^=) happy easter!" if today == sunday else None

    if month == 1:
        if day <= 3:
            return ["fireworks"], "(ﾉ◕ヮ◕)ﾉ･ﾟ✧ happy new year from béo!"
        return ["cocoa"], None
    if month == 2:
        if 7 <= day <= 14:
            return ["hearts"], "(=^･ω･^=)♡ happy valentine's day!" if day == 14 else None
        return [], None
    if month == 3:  # more flowers every week, butterflies from halfway
        return [f"spring{min(5, 1 + day // 6)}"] + (["butterfly"] if day >= 15 else []), None
    if month == 4:
        return ["eggs"], None
    if month == 5:
        return ["crown", "spring5", "butterfly"], None
    if month == 6:
        return ["strawberries", "butterfly"], None
    if month == 7:
        return ["summer"], None
    if month == 8:
        return ["watermelon"], None
    if month == 9:
        return ["apples"], None
    if month == 10:  # more pumpkins every week, witch hat in the last week
        extras = [f"pumpkins{min(5, 1 + day // 7)}"] + (["witch"] if day >= 25 else [])
        return extras, "(=ↀωↀ=) happy halloween!" if day == 31 else None
    if month == 11:
        return ["leaves"], None
    if month == 12 and day <= 26:
        # a different look every day: the hats take turns, and presents pile up
        hat = ["santa", "elf", "reindeer"][(day - 1) % 3]
        gifts = 6 if day >= 24 else 1 + (day - 1) // 4
        if day >= 24:
            hat = "santa"
        left = 25 - day
        if left > 1:
            greeting = f"(=^･ω･^=) {left} days until christmas!"
        elif left == 1:
            greeting = "(ﾉ◕ヮ◕)ﾉ christmas eve! tomorrow is christmas!"
        elif left == 0:
            greeting = "(ﾉ◕ヮ◕)ﾉ･ﾟ✧ merry christmas from béo!"
        else:
            greeting = "(=^‿^=) happy second christmas day!"
        return [hat, f"gifts{gifts}"], greeting
    return [], None


TIPS = {
    "umbrella": [
        "don't forget your umbrella today ヽ｀(=･ω･=)",
        "béo says: umbrella time! (=^ω^=)",
        "rainy day, take your umbrella and cozy socks (=˘ω˘=)",
    ],
    "cold": [
        "brrr, wear your warmest scarf today (=ᵒωᵒ=)",
        "bundle up, it's chilly out there! (=ㅇωㅇ=)",
        "perfect day for a hot chocolate (=˘ω˘=)",
    ],
    "freezing": [
        "it's freezing! hat, scarf, gloves, everything (=ᵒ﹏ᵒ=)",
        "careful, it might be slippery outside ❅(=･ω･=)",
    ],
    "sunny": [
        "sunny day! go get some sunshine ☼(=^‿^=)",
        "don't forget your sunscreen (=^ω^=)",
        "nice weather for a little walk (=^･ω･^=)",
    ],
    "cloudy": [
        "a calm grey day, you've got this (=^･ω･^=)♡",
        "cloudy, but béo still believes in you (=･ω･=)",
        "have a cozy day (=˘ω˘=)",
    ],
}


def tip(w, extras, today):
    """A cute tip that fits today's weather (the same one all day)."""
    if "umbrella" in extras:
        kind = "umbrella"
    elif w["temp"] <= 0:
        kind = "freezing"
    elif w["temp"] <= 5:
        kind = "cold"
    elif w["group"] == "sun":
        kind = "sunny"
    else:
        kind = "cloudy"
    return random.Random(today.toordinal()).choice(TIPS[kind])
