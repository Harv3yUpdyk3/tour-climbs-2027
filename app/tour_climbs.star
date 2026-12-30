"""
Applet: Tour Climbs 2027
Summary: 2027 Tour de France climbs
Description: The ten biggest climbs of the 2027 Tour de France, with real profiles colored by gradient and a rider going up.
Author: Will

Lengths, average gradients and dates are the published 2027 route figures.
Profiles were measured along the road from the side the Tour climbs, using
map data (c) OpenStreetMap contributors via Overture Maps, and Terrain Tiles.
"""

load("cache.star", "cache")
load("render.star", "render")
load("schema.star", "schema")
load("time.star", "time")

HOME_TZ = "America/New_York"  # used when the server has no time zone set
FONT = "tom-thumb"  # 4 pixels per letter, so 16 letters fill the screen
FRAME_MS = 100
STATS_FRAMES = 20
CLIMB_FRAMES = 78
STEEPEST_EXTRA = 14  # the rider slows down here so there is time to read it
SUMMIT_FRAMES = 18

WHITE = "#ffffff"
YELLOW = "#ffd800"
GREY = "#9aa3ad"

# From this gradient up: (bright once climbed, dim while still ahead)
COLORS = [
    (10, "#ff2020", "#7a0c0c"),
    (8, "#ff8000", "#753a00"),
    (6, "#ffd21e", "#6b5600"),
    (-99, "#2fcc4a", "#0d5a1c"),
]

RIDER = [
    "....P..",
    "..YYY..",
    "..Y..P.",
    ".WP..W.",
    "W.WPW.W",
    ".W...W.",
]
RIDER_COLORS = {"Y": YELLOW, "W": WHITE, "P": "#e8a070"}

def climb(short, name, stage, date, km, avg, top, grades, heights):
    return struct(short = short, name = name, stage = stage, date = date, km = km, avg = avg, top = top, grades = grades, heights = heights)

# grades: percent for each km (the last one may be a part km). heights: pixels, one per column.
CLIMBS = [
    climb(
        "GRAND COLOMBIER",
        "Grand Colombier",
        9,
        "2027-07-11",
        17.4,
        7.1,
        1501,
        [6.8, 10.1, 8.8, 7.3, 9.8, 10.4, 6.9, 3.2, 4.7, 10.1, 9.4, 8.1, 5.7, 1.5, 6.6, 4.9, 6.5, 8.5],
        [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12, 13, 13, 13],
    ),
    climb(
        "COLOMBIERE",
        "Col de la Colombière",
        11,
        "2027-07-14",
        15.9,
        7.0,
        1613,
        [4.1, 5.9, 8.7, 8.3, 6.9, 6.9, 3.1, 1.7, 4.6, 8.3, 9.2, 7.0, 7.1, 8.9, 11.8, 8.2],
        [1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 10, 10, 10, 10, 11, 11, 11, 11, 12, 12, 12, 12, 13, 13],
    ),
    climb(
        "COL DU PRE",
        "Col du Pré",
        11,
        "2027-07-14",
        12.6,
        7.8,
        1703,
        [4.5, 7.6, 7.0, 7.1, 2.8, 6.1, 8.2, 9.6, 8.9, 11.3, 8.7, 10.2, 8.9],
        [1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 8, 8, 8, 8, 9, 9, 9, 9, 9, 10, 10, 10, 11, 11, 11, 11, 12, 12, 12, 12, 13, 13, 13],
    ),
    climb(
        "BISANNE",
        "Montée de Bisanne",
        11,
        "2027-07-14",
        12.4,
        8.3,
        1723,
        [6.7, 7.7, 9.0, 9.0, 8.2, 9.1, 8.0, 9.1, 8.3, 5.4, 10.3, 9.0, 7.1],
        [1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 12, 12, 12, 12, 13, 13, 13],
    ),
    climb(
        "LUSETTE",
        "Col de la Lusette",
        14,
        "2027-07-17",
        11.6,
        7.3,
        1351,
        [5.6, 5.4, 4.8, 9.0, 6.4, 10.0, 8.2, 10.8, 10.4, 6.9, 3.8, 3.1],
        [1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 11, 11, 11, 12, 12, 12, 12, 12, 12, 12, 12, 13, 13, 13, 13, 13, 13],
    ),
    climb(
        "SOULOR",
        "Col du Soulor",
        18,
        "2027-07-22",
        11.8,
        7.3,
        1474,
        [7.7, 7.9, 3.4, 8.6, 8.4, 6.7, 8.4, 9.9, 8.8, 7.4, 7.5, 5.5],
        [1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 13, 13, 13, 13],
    ),
    climb(
        "TOURMALET",
        "Col du Tourmalet",
        18,
        "2027-07-22",
        19.0,
        7.4,
        2115,
        [5.8, 5.8, 7.1, 7.3, 7.6, 6.8, 7.7, 8.8, 8.2, 6.0, 5.5, 6.2, 8.2, 8.3, 5.6, 9.5, 7.4, 8.5, 10.0],
        [1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 13, 13],
    ),
    climb(
        "COL DU PORTET",
        "Col du Portet",
        18,
        "2027-07-22",
        16.0,
        8.7,
        2215,
        [11.1, 9.4, 10.1, 9.4, 8.5, 8.0, 8.3, 6.6, 9.5, 7.0, 8.4, 10.1, 8.7, 5.7, 9.4, 7.0],
        [1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12, 13, 13, 13],
    ),
    climb(
        "BURDINCURUTCHETA",
        "Col de Burdincurutcheta",
        19,
        "2027-07-23",
        8.7,
        9.3,
        1135,
        [10.9, 10.9, 9.3, 12.4, 4.2, 8.3, 9.5, 8.9, 9.1],
        [1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12, 13, 13, 13],
    ),
    climb(
        "SOUDET",
        "Col de Soudet",
        19,
        "2027-07-23",
        15.1,
        7.2,
        1540,
        [4.3, 4.3, 5.2, 3.3, 8.1, 11.0, 10.0, 1.3, 5.1, 11.6, 11.3, 4.3, 11.9, 7.1, 7.6],
        [1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 11, 11, 11, 12, 12, 12, 12, 12, 13, 13, 13],
    ),
]

# ---- Helpers -----------------------------------------------------------

def rounded(x):
    return int(x + 0.5)

def shade(grade, ahead):
    for least, bright, dim in COLORS:
        if rounded(grade) >= least:
            return dim if ahead else bright
    return GREY

def text(s, color = WHITE):
    return render.Text(s, font = FONT, color = color)

def at(left, top, child):
    return render.Padding(pad = (left, top, 0, 0), child = child)

def km_index(c, column):
    return min(int((column + 0.5) / 64 * c.km), len(c.grades) - 1)

def steepest_km(c):
    best = 0
    for i, g in enumerate(c.grades):
        whole = i < len(c.grades) - 1 or c.km - i >= 0.6
        if whole and g > c.grades[best]:
            best = i
    return best

# ---- Drawing -----------------------------------------------------------

def columns(c, ahead):
    return [render.Box(width = 1, height = h, color = shade(c.grades[km_index(c, x)], ahead)) for x, h in enumerate(c.heights)]

def sprite():
    return render.Column(children = [
        render.Row(children = [render.Box(width = 1, height = 1, color = RIDER_COLORS.get(p, "#0000")) for p in row.elems()])
        for row in RIDER
    ])

def ground(row):
    return render.Column(expanded = True, main_align = "end", children = [render.Row(cross_align = "end", children = row)])

def frame(c, title, info, ahead, bright, rider, x):
    left = min(max(x - 3, 0), 57)
    layers = [render.Box(width = 64, height = 32, color = "#000"), ground(ahead)]
    if x > 0:
        layers.append(ground(bright[:x + 1]))
    layers += [at(1, 0, title), at(1, 7, info), at(left, 32 - c.heights[min(x, 63)] - len(RIDER), rider)]
    return render.Stack(children = layers)

def ride_columns(c):
    """The column the rider is on in each frame. The steepest km gets extra time."""
    steep = steepest_km(c)
    inside = [x for x in range(64) if km_index(c, x) == steep]
    path = []
    for i in range(CLIMB_FRAMES):
        x = i * 63 // (CLIMB_FRAMES - 1)
        if x in inside and x not in path:
            path += [x] * (STEEPEST_EXTRA // len(inside))
        path.append(x)
    return path

def between(left, right):
    return render.Box(width = 62, height = 6, child = render.Row(expanded = True, main_align = "space_between", children = [left, right]))

def countdown(c, today):
    when = time.parse_time(c.date + "T12:00:00Z")
    days = rounded((when - time.parse_time(today + "T12:00:00Z")).hours / 24) if c.date >= today else -1
    date = when.format("Jan 2").upper()
    if days < 0:
        return between(text(date, GREY), text("STAGE %d" % c.stage, GREY))
    if days == 0:
        return between(text("STAGE %d" % c.stage), text("TODAY", YELLOW))
    return between(text(date), text("%d DAY%s" % (days, "" if days == 1 else "S"), YELLOW))

def animation(c, today):
    ahead, bright, rider = columns(c, True), columns(c, False), sprite()
    title = text(c.short)
    stats = between(text("%sKM" % c.km), text("AVG %s%%" % c.avg))
    frames = [frame(c, title, stats, ahead, bright, rider, 0)] * STATS_FRAMES
    frames += [frame(c, title, countdown(c, today), ahead, bright, rider, 0)] * STATS_FRAMES

    steep = steepest_km(c)
    drawn = {}
    for x in ride_columns(c):
        if x not in drawn:
            i = km_index(c, x)
            grade = text("%d%%" % rounded(c.grades[i]), shade(c.grades[i], False))
            label = text("STEEPEST KM", WHITE) if i == steep else text("KM %d" % (i + 1), GREY)
            drawn[x] = frame(c, title, between(label, grade), ahead, bright, rider, x)
        frames.append(drawn[x])
    top = between(text("SUMMIT", YELLOW), text("%dM" % c.top))
    frames += [frame(c, title, top, ahead, bright, rider, 63)] * SUMMIT_FRAMES
    return render.Animation(children = frames)

# ---- Choosing a climb --------------------------------------------------

def toggle_id(c):
    return "show_" + c.short.lower().replace(" ", "_")

def in_group(c, group, config):
    if group == "alps":
        return c.stage in (9, 11)
    if group == "pyrenees":
        return c.stage in (18, 19)
    if group == "checked":
        return config.bool(toggle_id(c), False)
    return group == "all" or c.short == group  # earlier versions saved a single climb's name

def pick(config, today, now):
    group = config.get("climb") or "all"
    if group == "next":
        for c in CLIMBS:
            if c.date >= today:
                return c
        group = "all"
    chosen = [c for c in CLIMBS if in_group(c, group, config)] or CLIMBS

    # Take turns. On the day of a mountain stage, only that day's climbs.
    pool = [c for c in chosen if c.date == today] or chosen
    if len(pool) == 1:
        return pool[0]
    last = cache.get("turn")
    turn = int(last) + 1 if last else int(now.unix // 300)
    cache.set("turn", str(turn), ttl_seconds = 604800)
    return pool[turn % len(pool)]

def main(config):
    now = time.now().in_location(HOME_TZ) if time.tz() in ("", "UTC", "Local") else time.now()
    today = config.get("test_date") or now.format("2006-01-02")
    c = pick(config, today, now)
    return render.Root(delay = FRAME_MS, show_full_animation = True, child = animation(c, today))

def get_schema():
    return schema.Schema(version = "1", fields = [
        schema.Dropdown(
            id = "climb",
            name = "Climbs to show",
            desc = "They take turns. To choose your own, pick Only the ones I check.",
            icon = "mountain",
            default = "all",
            options = [
                schema.Option(display = "All ten climbs", value = "all"),
                schema.Option(display = "Only the ones I check", value = "checked"),
                schema.Option(display = "Alps and Jura", value = "alps"),
                schema.Option(display = "Pyrenees", value = "pyrenees"),
                schema.Option(display = "Next one on the Tour", value = "next"),
            ],
        ),
    ] + [
        schema.Toggle(
            id = toggle_id(c),
            name = c.name,
            desc = "Stage %d, %s. Used with Only the ones I check." % (c.stage, time.parse_time(c.date + "T12:00:00Z").format("January 2")),
            icon = "mountain",
            default = False,
        )
        for c in CLIMBS
    ])
