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
    "q": (95, 95, 110),     # dark marks (tabby stripes, spots), set per coat
    "s": (252, 248, 242),   # light marks (tuxedo chest), set per coat
    # outfits
    "o": (255, 105, 170),   # sunglasses frame
    "S": (70, 30, 90),      # sunglasses lens
    "r": (245, 105, 160),   # scarf
    "P": (255, 255, 255),   # little hearts and dots
    "h": (255, 160, 195),   # beanie
    "j": (210, 60, 130),    # beanie rim
    "D": (255, 255, 255),   # bows
    "A": (225, 45, 60),     # santa hat / lantern red
    "W": (255, 255, 255),   # santa hat fluff
    "B": (255, 205, 60),    # gold
    "t": (60, 150, 85),     # elf hat green
    "J": (185, 125, 70),    # antlers
    "K": (245, 140, 40),    # pumpkin / leaves orange
    "R": (215, 85, 45),     # autumn leaves red
    "Q": (110, 65, 160),    # witch hat purple
    "I": (190, 160, 255),   # lavender (eggs, flowers)
    "H": (255, 95, 120),    # watermelon / hearts
    "l": (150, 95, 60),     # mug, mooncake, stems
    "m": (230, 170, 90),    # mooncake golden
    "X": (120, 190, 255),   # present blue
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

# ---------- other cats people can pick (Béo, the calico, is the default) ----------

# CAT without the calico patches, for the cats that have one main color.
# a and n stay only in the tail, so a coat can color the tail on its own.
SOLID_CAT = ["".join("#" if c in "an" and x <= 14 else c for x, c in enumerate(row)) for row in CAT]


def marks(*rows):
    """A markings layer on top of the cat: q = dark marks, s = light marks, . = nothing."""
    return list(rows)


TABBY_MARKS = marks(
    "....................",
    "....................",
    "....................",
    "....................",
    ".......q..q.........",
    "........qq..........",
    "....................",
    "....................",
    "...q..........q.....",
    "....q........q......",
    "....................",
    "....q.........q.....",
    "...qq.......qq......",
    "....................",
    "...qq.......qq......",
    "....................",
    "...qq........q......",
)
# like TABBY_MARKS, plus a white muzzle and chin
GREY_TABBY_MARKS = TABBY_MARKS[:8] + [
    "...q..ssssss..q.....",
    "....q..ssss..q......",
] + TABBY_MARKS[10:]

SHORT_TAIL = {"grey tabby"}  # a little stub instead of a long tail
STUB = ["OO.", "OaO", "OO."]

SIAMESE_MARKS = marks(
    "....................",
    "....q........q......",
    "....q........q......",
    "....q........q......",
    "....................",
    "....................",
    "......qqqqqq........",
    "......qq..qq........",
    ".......qqqq.........",
    "........qq..........",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "......qq..qq........",
)
TUXEDO_MARKS = marks(
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "......ss..ss........",
    "......ssssss........",
    ".......ssss.........",
    ".......ssss.........",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "....................",
    "......ss..ss........",
)
COW_MARKS = marks(
    "....................",
    "....................",
    "....................",
    "....................",
    ".........qqqq.......",
    "..........q.........",
    "....................",
    "....................",
    "....................",
    "....................",
    "....qq..............",
    "...qqq..............",
    "...qq...............",
    "............qq......",
    "...........qqq......",
    "...........qq.......",
    "....q...............",
)
TORTIE_MARKS = marks(
    "....................",
    "....q...............",
    "....q...............",
    "......q.............",
    ".....q.....qq.......",
    ".......q............",
    "..........q.........",
    "......q.............",
    "...q.....qq...q.....",
    "......q.......q.....",
    "....qq....q.........",
    "............qq......",
    "...q.........q......",
    "....q....q..qq......",
    ".....q.....q........",
    "...q.........qq.....",
    ".......q..q.........",
    "....q.......q.......",
)

EYES = {
    "blue": {"e": (80, 170, 255), "f": (80, 170, 255)},
    "green": {"e": (110, 200, 110), "f": (110, 200, 110)},
    "amber": {"e": (255, 185, 50), "f": (255, 185, 50)},
    "odd": {"e": (80, 170, 255), "f": (255, 185, 50)},  # one of each, like Béo
}

# name -> (sprite, markings, colors, eyes)
COATS = {
    "calico": (CAT, None, {}, "odd"),
    "white": (SOLID_CAT, None, {"a": (236, 226, 214), "n": (236, 226, 214)}, "blue"),
    "grey": (SOLID_CAT, None, {"#": (170, 172, 185), "g": (205, 207, 218), "a": (170, 172, 185),
                               "n": (170, 172, 185), "O": (60, 60, 72)}, "green"),
    "black": (SOLID_CAT, None, {"#": (55, 50, 62), "g": (75, 70, 85), "a": (55, 50, 62), "n": (55, 50, 62),
                                "O": (25, 22, 30), "i": (200, 120, 150)}, "amber"),
    "ginger": (SOLID_CAT, None, {"#": (245, 165, 85), "g": (255, 220, 170), "a": (245, 165, 85),
                                 "n": (245, 165, 85), "O": (110, 60, 35)}, "green"),
    "cream": (SOLID_CAT, None, {"#": (250, 232, 200), "g": (255, 245, 225), "a": (250, 232, 200),
                                "n": (250, 232, 200)}, "amber"),
    "brown": (SOLID_CAT, None, {"#": (165, 120, 90), "g": (215, 180, 150), "a": (165, 120, 90),
                                "n": (165, 120, 90), "O": (70, 45, 35)}, "green"),
    "russian blue": (SOLID_CAT, None, {"#": (140, 155, 180), "g": (170, 182, 204), "a": (140, 155, 180),
                                       "n": (140, 155, 180), "O": (50, 55, 75)}, "green"),
    "grey tabby": (SOLID_CAT, GREY_TABBY_MARKS, {"#": (180, 182, 192), "g": (225, 226, 232), "a": (95, 95, 110),
                                                 "n": (180, 182, 192), "q": (95, 95, 110), "s": (250, 250, 252),
                                                 "O": (55, 55, 68)}, "amber"),
    "orange tabby": (SOLID_CAT, TABBY_MARKS, {"#": (248, 175, 95), "g": (255, 225, 180), "a": (210, 110, 40),
                                              "n": (248, 175, 95), "q": (210, 110, 40), "O": (110, 60, 35)}, "amber"),
    "siamese": (SOLID_CAT, SIAMESE_MARKS, {"#": (245, 232, 210), "g": (250, 242, 228), "a": (110, 80, 65),
                                           "n": (110, 80, 65), "q": (110, 80, 65)}, "blue"),
    "tuxedo": (SOLID_CAT, TUXEDO_MARKS, {"#": (50, 46, 58), "g": (252, 248, 242), "a": (50, 46, 58),
                                         "n": (50, 46, 58), "s": (252, 248, 242), "O": (25, 22, 30)}, "green"),
    "cow": (SOLID_CAT, COW_MARKS, {"a": (252, 248, 242), "n": (50, 46, 58), "q": (50, 46, 58)}, "amber"),
    "tortie": (SOLID_CAT, TORTIE_MARKS, {"#": (60, 45, 45), "g": (85, 65, 60), "a": (225, 125, 50),
                                         "n": (60, 45, 45), "q": (225, 125, 50), "O": (30, 22, 25)}, "amber"),
    "pink": (SOLID_CAT, None, {"#": (255, 200, 220), "g": (255, 225, 238), "a": (255, 200, 220),
                               "n": (255, 200, 220), "O": (150, 70, 110), "b": (255, 140, 180)}, "blue"),
    "lavender": (SOLID_CAT, None, {"#": (215, 195, 250), "g": (235, 222, 255), "a": (215, 195, 250),
                                   "n": (215, 195, 250), "O": (95, 70, 140)}, "odd"),
}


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

SANTA = [  # December: Santa hat, the tip bends over with a pom-pom
    "...AAAAA....",
    "..AAAAAAAAA.",
    "..AAAAAAAAWW",
    ".AAAAAAA..WW",
    "AAAAAAAAAA..",
    "WWWWWWWWWW..",
    "CWCWCWCWCW..",
]

ELF = [  # December: elf hat with a bell
    ".....Bt.....",
    ".....ttt....",
    "....ttttt...",
    "...ttttttt..",
    "..ttttttttt.",
    ".AAAAAAAAAA.",
]

ANTLERS = [  # December: reindeer antlers (and a red nose, see draw_frame)
    "J.J......J.J",
    "JJJ......JJJ",
    ".JJ......JJ.",
    "..J......J..",
]

GIFTS = [  # December: presents that pile up as Christmas gets closer
    (["A.A..", ".A...", "bbAbb", "bbAbb", "bbAbb"], 2, -6),
    (["..B..", "XXBXX", "XXBXX", "XXBXX"], 37, -5),
    (["B.B..", ".B...", "ttBtt", "ttBtt", "ttBtt"], 8, -6),
    (["..W..", "AAWAA", "AAWAA", "AAWAA"], 42, -5),
    (["..A.", "BBAB", "BBAB"], 3, -9),
    (["..A..", "WWAWW", "WWAWW"], 38, -8),
]

LANTERN = [  # Tet
    ".B.",
    "AAA",
    "ABA",
    "AAA",
    ".B.",
]

# ---- monthly decorations ----
# each item: (sprite, x, y counted from the bottom of the picture)
DECOR = {
    "cocoa": [([".WWW.", "WpWWl", "WWWWl", ".WWW."], 38, -6)],
    "spring": [(["p.", "t."], 3, -5), (["B.", "t."], 7, -4), (["I.", "t."], 39, -5), (["p.", "t."], 44, -4), (["W.", "t."], 11, -4)],
    "eggs": [([".X.", "XWX", "XXX"], 4, -5), ([".p.", "pBp", "ppp"], 9, -5), ([".B.", "BIB", "BBB"], 38, -5), ([".I.", "IpI", "III"], 43, -5)],
    "strawberries": [(["t.t", "AAA", "ABA", ".A."], 4, -6), (["t.t", "AAA", "ABA", ".A."], 9, -5), (["t.t", "AAA", "ABA", ".A."], 40, -6)],
    "summer": [([".AW.", "AWXB", "WXBA", ".BA."], 4, -6), (["...B...", "..BBB..", ".BBBBB.", "BBBBBBB"], 37, -6)],
    "watermelon": [(["HnHHnH", ".HHHH.", "..tt.."], 4, -5), (["HHnH", ".tt."], 40, -4)],
    "mooncake": [([".mmmm.", "mmllmm", "mlmmlm", ".mmmm."], 39, -6)],
    "apples": [(["l.", "AA"], 5, -4), (["t.", "AA"], 9, -4), ([".l", "AA"], 41, -4)],
    "pumpkins": [([".l.", "KKK", "KnK", "KKK"], 3, -6), ([".t..", "KKKK", "KnnK", "KKKK"], 38, -6),
                 ([".l.", "KKK", "KKK"], 9, -5), ([".l.", "KKK", "KKK"], 43, -5), ([".t.", "KKK", "KKK"], 5, -9)],
}

WITCH = [  # October: witch hat
    "......QQ...",
    ".....QQQ...",
    "....QQQQ...",
    "...QQQQQQ..",
    "...BBBBBB..",
    "QQQQQQQQQQQQ",
]

BUNNY = [  # Easter: bunny ears
    ".WW......WW.",
    ".WpW....WpW.",
    ".WpW....WpW.",
    "..WW....WW..",
]

CROWN = [  # May: flower crown
    ".p.B.I.p.B.I",
    "ttttttttttt.",
]

STAR_LANTERN = [  # Tet Trung Thu: star lantern on a stick
    "l.....",
    ".l....",
    "..l...",
    "...B..",
    "..BAB.",
    "BAAAAB",
    ".BAAB.",
    ".B..B.",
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


def draw_frame(group, extras, f=0, coat="calico", eyes=None):
    """Draws frame f of the animation as a small (W x H) image.
    group: sun / cloudy / rain / snow / storm.
    extras: umbrella, scarf, hat, nonla, and for special days santa, tet.
    coat: which cat (see COATS), eyes: blue / green / amber / odd (None = the coat's own)."""
    sprite, markings, coat_colors, coat_eyes = COATS.get(coat, COATS["calico"])
    palette = {**COLORS, **coat_colors, **EYES.get(eyes or coat_eyes, EYES["odd"])}
    if {"santa", "elf", "reindeer", "witch", "bunny", "crown"} & set(extras):  # a special hat replaces the normal one
        extras = [e for e in extras if e not in ("hat", "nonla")] + ["hat_special"]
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

    # presents under the tree, e.g. "gifts3" = 3 presents
    for e in extras:
        if e.startswith("gifts"):
            for rows, gx, gy in GIFTS[:int(e[5:])]:
                stamp(rows, gx, H + gy)

    # monthly decorations on the ground (e.g. "pumpkins3" = the first 3 pumpkins)
    for e in extras:
        name = e.rstrip("0123456789")
        if name in DECOR:
            count = int(e[len(name):] or len(DECOR[name]))
            for rows, dx, dy in DECOR[name][:count]:
                stamp(rows, dx, H + dy)

    # things flying through the sky
    prnd = random.Random("sky")
    if "fireworks" in extras:
        for i, (bx, by) in enumerate(((8, 6), (38, 9), (24, 4))):
            r = (f + i * 4) % 6  # each firework grows, then fades
            if 1 <= r <= 4:
                col = "XpBW"[i % 4] if r < 4 else "C"
                for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r), (r - 1, r - 1), (1 - r, r - 1), (r - 1, 1 - r), (1 - r, 1 - r)):
                    stamp([col], bx + dx, by + dy)
    if "hearts" in extras:
        for i in range(6):
            x, y = prnd.randrange(2, W - 5), prnd.randrange(24)
            stamp(["p.p", "ppp", ".p."], x + round(math.sin(loop + i)), H - 6 - (y + f * 2) % 24)
    if "butterfly" in extras:  # two big butterflies, high up and away from Béo
        for i, (bx, by, col) in enumerate(((5, 7, "p"), (37, 15, "I"))):
            x, y = bx + round(3 * math.sin(loop + i * 2)), by + round(2 * math.cos(2 * loop + i))
            c = col
            rows = ([c + c + "." + c + c, c + c + "n" + c + c, "." + c + "n" + c + ".", c + "..." + c] if f % 4 < 2
                    else ["." + c + "." + c + ".", "." + c + "n" + c + ".", "..n..", "....."])
            stamp(rows, x, y)
    if "leaves" in extras:
        for i in range(10):
            x, y, phase = prnd.randrange(W - 2), prnd.randrange(24), prnd.random() * 6
            stamp(["KR"[i % 2] + ".", "." + "KRB"[i % 3]], x + round(2 * math.sin(loop + phase)), 6 + (y + f * 2) % 24)
    if "starlantern" in extras:
        stamp(STAR_LANTERN, 40 + round(math.sin(loop)), 10)

    # red and gold confetti and lanterns for Tet
    if "tet" in extras:
        colors = "BA"
        crnd = random.Random("confetti")
        for i in range(16):
            x, y = crnd.randrange(W), crnd.randrange(24)
            stamp([colors[i % len(colors)]], x + round(math.sin(loop + i)), 4 + (y + f * 2) % 24)
    if "tet" in extras:
        swing = round(math.sin(loop))
        stamp(LANTERN, 2 + swing, 1)
        stamp(LANTERN, W - 5 - swing, 1)

    # umbrella stick, drawn before the cat so it goes behind her head and shoulder
    if "umbrella" in extras:
        top = CY - (10 if {"santa", "elf", "reindeer", "hat", "witch", "bunny"} & set(extras) else 9) + 7
        (x0, y0), (x1, y1) = (UX + 10, top), (CX + 1, CY + 12)
        for i in range(y1 - y0 + 1):
            stamp(["k"], round(x0 + (x1 - x0) * i / (y1 - y0)), y0 + i)

    # the cat
    stamp(sprite, CX, CY)
    if markings:
        stamp(markings, CX, CY)
    if f % 6 >= 3:  # tail wag
        for y in range(12, 16):
            for x in range(16, 20):
                px.pop((CX + x, CY + y), None)
        stamp(TAIL_UP, CX + 16, CY + 11)
    if coat in SHORT_TAIL:
        for y in range(11, 19):
            for x in range(16, 20):
                px.pop((CX + x, CY + y), None)
        stamp(STUB, CX + 15, CY + (14 if f % 6 >= 3 else 15))  # the stub wiggles too
    if f == 8 and "sunglasses" not in extras:  # blink
        for ex in (4, 11):
            stamp(["###", "OOO"] if coat != "siamese" else ["qqq", "OOO"], CX + ex, CY + 5)

    # outfit
    if "sunglasses" in extras:
        stamp(SUNGLASSES, CX + 3, CY + 4)
    if "scarf" in extras:
        stamp(SCARF, CX + 3, CY + 9)
    if "hat" in extras:
        stamp(BEANIE, CX + 4, CY - 1)
    if "santa" in extras:
        stamp(SANTA, CX + 4, CY - 2)
    if "elf" in extras:
        stamp(ELF, CX + 3, CY - 2)
    if "witch" in extras:
        stamp(WITCH, CX + 3, CY - 2)
    if "bunny" in extras:
        stamp(BUNNY, CX + 3, CY - 3)
    if "crown" in extras:
        stamp(CROWN, CX + 3, CY + 2)
    if "reindeer" in extras:
        stamp(ANTLERS, CX + 3, CY - 1)
        stamp(["AA"], CX + 8, CY + 7)  # red Rudolph nose
    if "nonla" in extras:
        stamp(NON_LA, CX - 1, CY - 2)
    if "umbrella" in extras:
        stamp(UMBRELLA, UX, CY - (10 if {"santa", "elf", "reindeer", "hat", "witch", "bunny"} & set(extras) else 9))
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
        img.putpixel((x, y), palette[c])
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


def draw_cat(group, extras, coat="calico", eyes=None):
    """One still picture (PNG)."""
    return draw_frame(group, extras, 0, coat, eyes).resize((W * SCALE, H * SCALE), Image.NEAREST)


def draw_cat_gif(group, extras, coat="calico", eyes=None):
    """The animated GIF, returned as bytes."""
    frames = [draw_frame(group, extras, f, coat, eyes).resize((W * SCALE, H * SCALE), Image.NEAREST)
              for f in range(FRAMES)]
    return frames_to_gif(frames)


def draw_forecast_gif(days, coat="calico", eyes=None):
    """Several cats side by side, one per day. days is a list of (group, extras)."""
    scale, gap = SCALE // 2, 6
    w, h = W * scale, H * scale
    frames = []
    for f in range(FRAMES):
        sheet = Image.new("RGB", (w * len(days) + gap * (len(days) - 1), h), (255, 255, 255))
        for i, (group, extras) in enumerate(days):
            img = draw_frame(group, extras, f, coat, eyes).resize((w, h), Image.NEAREST)
            sheet.paste(img, (i * (w + gap), 0))
        frames.append(sheet)
    return frames_to_gif(frames)


def frames_to_gif(frames):
    buf = io.BytesIO()
    frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:],
                   duration=SPEED, loop=0, disposal=2)
    return buf.getvalue()
