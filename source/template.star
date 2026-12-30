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
#CLIMBS#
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

def pick(choice, today, now):
    for c in CLIMBS:
        if c.short == choice:
            return c
    if choice == "next":
        for c in CLIMBS:
            if c.date >= today:
                return c

    # Take turns. On the day of a mountain stage, only that day's climbs.
    pool = [c for c in CLIMBS if c.date == today] or CLIMBS
    last = cache.get("turn")
    turn = int(last) + 1 if last else int(now.unix // 300)
    cache.set("turn", str(turn), ttl_seconds = 604800)
    return pool[turn % len(pool)]

def main(config):
    now = time.now().in_location(HOME_TZ) if time.tz() in ("", "UTC", "Local") else time.now()
    today = config.get("test_date") or now.format("2006-01-02")
    c = pick(config.get("climb") or "all", today, now)
    return render.Root(delay = FRAME_MS, show_full_animation = True, child = animation(c, today))

def get_schema():
    return schema.Schema(version = "1", fields = [
        schema.Dropdown(
            id = "climb",
            name = "Climb",
            desc = "Take turns, or always show one.",
            icon = "mountain",
            default = "all",
            options = [
                schema.Option(display = "Take turns", value = "all"),
                schema.Option(display = "Next one on the Tour", value = "next"),
            ] + [schema.Option(display = c.name, value = c.short) for c in CLIMBS],
        ),
    ])
