"""Draws the pixel cat. Every sprite is a grid of letters, each letter is a color ('.' = see-through)."""

import io
import math
import random

from PIL import Image

COLORS = {
    # cat (calico)
    "O": (70, 52, 52),      # outline
    "#": (252, 248, 242),   # white fur
    "g": (236, 226, 214),   # belly / paws shade
    "a": (240, 145, 60),    # orange patch
    "n": (45, 42, 52),      # black patch
    "i": (255, 160, 190),   # inner ear
    "e": (80, 170, 255),    # left eye (blue)
    "f": (255, 185, 50),    # right eye (amber)
    "E": (25, 25, 35),      # pupil
    "w": (255, 255, 255),   # shine
    "b": (255, 130, 165),   # blush
    "p": (255, 110, 150),   # nose
    # outfits
    "o": (255, 105, 170),   # sunglasses frame
    "S": (70, 30, 90),      # sunglasses lens
    "r": (245, 105, 160),   # scarf
    "P": (255, 255, 255),   # little hearts and dots
    "h": (255, 160, 195),   # beanie
    "j": (210, 60, 130),    # beanie rim
    "D": (255, 255, 255),   # bows
    "u": (255, 160, 195),   # umbrella
    "U": (210, 60, 130),    # umbrella rim
    "k": (120, 80, 60),     # handle
    "N": (240, 210, 140),   # non la (straw)
    "M": (205, 165, 100),   # non la stripes
    "L": (150, 105, 65),    # non la rim
    # sky
    "y": (255, 215, 70),    # sun
    "Y": (255, 240, 150),   # sun rays
    "V": (255, 240, 150),   # sun shine
    "c": (250, 250, 255),   # cloud
    "C": (215, 222, 235),   # cloud shade
    "d": (165, 205, 255),   # raindrop
    "z": (255, 235, 80),    # lightning
    "x": (255, 255, 255),   # snowflake
    "G": (110, 190, 110),   # grass
    "F": (85, 160, 90),     # grass dark
}

SKY = {  # (top color, bottom color)
    "sun": ((95, 180, 255), (255, 205, 235)),
    "cloudy": ((150, 165, 225), (245, 200, 225)),
    "rain": ((80, 100, 170), (170, 150, 210)),
    "snow": ((170, 195, 250), (245, 225, 255)),
    "storm": ((40, 35, 85), (120, 70, 140)),
}


CAT = [
    "...OO........OO.....",
    "...OaO......OnO.....",
    "...OaiO....OinO.....",
    "...Oai#OOOO#inO.....",
    "..Oaa#########nO....",
    "..O#eEe####fEf#O....",
    "..O#eEe####fEf#O....",
    "..O#bb##pp##bb#O....",
    "..O############O....",
    "...O##########O.....",
    "...Onn########O.....",
    "...Onnngggg##aO.....",
    "..O#nnngggg#aaaO..OO",
    "..O##n#gggg#aaaO.OaO",
    "..O####gggg#aaaOOaO.",
    "..O####gggg##aaOaO..",
    "..O#####gg####aOnO..",
    "..O############OnO..",
    "..O###gg##gg###OO...",
    "...OOOOOOOOOOOO.....",
]

SUNGLASSES = [
    "oooooooooooo",
    "oSwSo..oSwSo",
    "oSSSo..oSSSo",
    ".oSo....oSo.",
]

SCARF = [
    "rrrrrrrrrrrr",
    "rPrPrrrPrPrr",
    "..rr........",
    "..PP........",
    "..rr........",
    "..rr........",
]

BEANIE = [
    "..........",
    "...hhhh...",
    "..hhhhhhDD",
    ".hhhhhhDPD",
    "hhhhhhhhDD",
    "jjjjjjjjjj",
]

UMBRELLA = [
    ".......DDuDD........",
    ".....uuDuuuDuuu.....",
    "...uuuuuuuuuuuuuu...",
    "..uuuPuuuuuuuuPuuu..",
    ".uuuuuuuuPuuuuuuuuu.",
    "uuPuuuuuuuuuuuuuPuuu",
    "U.UU.UU.UU.UU.UU.UU.",
]

NON_LA = [  # Vietnamese conical hat
    ".........NN.........",
    ".......NNMMNN.......",
    ".....NNNNMMNNNN.....",
    "...NNMNNNMMNNNMNN...",
    ".NNNMNNNNMMNNNNMNNN.",
    "LLLLLLLLLLLLLLLLLLLL",
]

PAW = [  # front paw that holds the umbrella
    ".OO.",
    "O#gO",
    "OggO",
    ".OO.",
]

SUN = [
    "...Y....Y...",
    "....yyyy....",
    "Y.yyyyyyyy.Y",
    "..yyVyyyyy..",
    ".yyyVyyyyyy.",
    ".yyyyyyyyyy.",
    "..yyyyyyyy..",
    "Y.yyyyyyyy.Y",
    "....yyyy....",
    "...Y....Y...",
]

TAIL_UP = [  # second tail position for the wag
    "OO.",
    "OaO",
    "OaO",
    "OaO",
    "aO.",
]

CLOUD = [
    "....cccc.......",
    "..cccccccc.....",
    ".ccccccccccccc.",
    "cccccccccccccccc",
    ".CCCCCCCCCCCCC.",
]

LIGHTNING = [
    "...zz",
    "..zz.",
    ".zzzz",
    "...z.",
    "..z..",
    ".z...",
]

SNOWFLAKE = [".x.", "xxx", ".x."]

W, H = 48, 40    # canvas size in pixels
CX, CY = 15, 18  # where the cat sits
UX = CX - 1      # where the umbrella is (centered above her head)
SCALE = 10       # 48 x 40 pixels -> 480 x 400 picture
FRAMES = 12      # frames in the GIF
SPEED = 350      # milliseconds per frame (higher = slower)


def draw_frame(group, extras, f=0):
    """Draws frame f of the animation as a small (W x H) image.
    group: sun / cloudy / rain / snow / storm. extras: umbrella, scarf, hat, sunglasses."""
    px = {}

    def stamp(rows, ox, oy):
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != "." and 0 <= ox + x < W and 0 <= oy + y < H:
                    px[(ox + x, oy + y)] = c

    loop = 2 * math.pi * f / FRAMES        # goes once around the circle per loop
    drift = round(1.5 * math.sin(loop))    # clouds float left and right

    # sky details
    if group == "sun":
        twinkle = f % 4 >= 2
        stamp([r.replace("Y", ".") if twinkle else r for r in SUN], W - 14, 2)
    if group == "cloudy":
        stamp(CLOUD, W - 19 + drift, 3)
        stamp(CLOUD, 2 - drift, 7)
        stamp(CLOUD, 20 + drift, 1)
    rnd = random.Random(group)  # same "random" pattern every time
    if group in ("rain", "storm", "snow"):
        # (x, y) of each cloud; rain and snow only fall from underneath a cloud
        clouds = [(4 - drift, 3), (W - 20 + drift, 2)]
        fall = 24  # drops fall 24 pixels, then start again (2 pixels x 12 frames = a seamless loop)
        for cx, cy in clouds:
            top = cy + 4  # the bottom edge of this cloud
            if group == "snow":
                for _ in range(7):
                    x, y, phase = cx + rnd.randrange(1, 12), rnd.randrange(fall), rnd.random() * 6
                    sway = round(math.sin(loop + phase))
                    stamp(SNOWFLAKE, x + sway, top + (y + f * 2) % fall)
            else:
                for _ in range(14):
                    x, y = cx + rnd.randrange(2, 14), rnd.randrange(fall)
                    stamp(["d", "d"], x, top + (y + f * 2) % fall)
        for cx, cy in clouds:  # clouds go on top, so the drops seem to come out of them
            stamp(CLOUD, cx, cy)
    flash = group == "storm" and f in (0, 1, 6)
    if flash:
        stamp(LIGHTNING, W - 9, 7)

    # umbrella stick, drawn before the cat so it goes behind her head and shoulder
    if "umbrella" in extras:
        top = CY - (10 if "hat" in extras else 9) + 7
        (x0, y0), (x1, y1) = (UX + 10, top), (CX + 1, CY + 12)
        for i in range(y1 - y0 + 1):
            stamp(["k"], round(x0 + (x1 - x0) * i / (y1 - y0)), y0 + i)

    # the cat
    stamp(CAT, CX, CY)
    if f % 6 >= 3:  # tail wag
        for y in range(12, 16):
            for x in range(16, 20):
                px.pop((CX + x, CY + y), None)
        stamp(TAIL_UP, CX + 16, CY + 11)
    if f == 8 and "sunglasses" not in extras:  # blink
        for ex in (4, 11):
            stamp(["###", "OOO"], CX + ex, CY + 5)

    # outfit
    if "sunglasses" in extras:
        stamp(SUNGLASSES, CX + 3, CY + 4)
    if "scarf" in extras:
        stamp(SCARF, CX + 3, CY + 9)
    if "hat" in extras:
        stamp(BEANIE, CX + 4, CY - 1)
    if "nonla" in extras:
        stamp(NON_LA, CX - 1, CY - 2)
    if "umbrella" in extras:
        stamp(UMBRELLA, UX, CY - (10 if "hat" in extras else 9))
        stamp(PAW, CX, CY + 11)  # her paw holding the stick

    # sky gradient (lighter when lightning flashes)
    img = Image.new("RGB", (W, H))
    top, bottom = SKY.get(group, SKY["cloudy"])
    if flash and f == 0:
        top, bottom = (tuple(min(255, c + 45) for c in top), tuple(min(255, c + 45) for c in bottom))
    bands = 7
    for y in range(H):
        t = min(int(y / H * bands), bands - 1) / (bands - 1)   # pixel-style banding
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            img.putpixel((x, y), col)

    draw_ground(img, group)

    for (x, y), c in px.items():
        img.putpixel((x, y), COLORS[c])
    return img


TERRACES = [(150, 215, 110), (120, 200, 100), (95, 180, 90), (165, 225, 120)]
DIM = {"sun": 0, "cloudy": .15, "rain": .3, "snow": .1, "storm": .5}  # darker on grey days


def mix(c, d, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c, d))


def draw_ground(img, group):
    """Rice terraces, like in Sapa: curved green steps with water shining on each edge."""
    for x in range(W):
        for step in range(7):  # from far away (top) to close by (bottom)
            top = H - 22 + step * 3 + round(1.5 * math.sin(x / 7 + step * 0.8))
            col = (240, 245, 255) if group == "snow" else TERRACES[step % 4]
            col = mix(col, (40, 35, 70), DIM.get(group, 0))
            for y in range(max(0, top), H):
                img.putpixel((x, y), col)
            if 0 <= top < H:
                img.putpixel((x, top), mix(col, (170, 210, 235), .55))
    if group != "snow":
        plant = mix((70, 150, 70), (40, 35, 70), DIM.get(group, 0))
        for i, x in enumerate(range(3, W, 6)):  # little rice plants
            y = H - 3 + (i % 2)
            img.putpixel((x, y), plant)
            img.putpixel((x, y - 1), plant)


def draw_cat(group, extras):
    """One still picture (PNG)."""
    return draw_frame(group, extras, 0).resize((W * SCALE, H * SCALE), Image.NEAREST)


def draw_cat_gif(group, extras):
    """The animated GIF, returned as bytes."""
    frames = [draw_frame(group, extras, f).resize((W * SCALE, H * SCALE), Image.NEAREST)
              for f in range(FRAMES)]
    return frames_to_gif(frames)


def frames_to_gif(frames):
    buf = io.BytesIO()
    frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:],
                   duration=SPEED, loop=0, disposal=2)
    return buf.getvalue()
