"""
Applet: Tour Climbs 2027
Summary: 2027 Tour de France climbs
Description: The ten biggest climbs of the 2027 Tour de France, with real profiles colored by gradient and a rider going up.
Author: Will

Lengths, average gradients and dates are the published 2027 route figures.
Profiles were measured along the road from the side the Tour climbs, using
map data (c) OpenStreetMap contributors via Overture Maps, and Terrain Tiles.
The views were drawn from the same data at real viewpoints, with the statue,
the chalet, the riders and the animals added by hand.
"""

load("cache.star", "cache")
load("encoding/base64.star", "base64")
load("render.star", "render")
load("schema.star", "schema")
load("time.star", "time")

HOME_TZ = "America/New_York"  # used when the server has no time zone set
FONT = "tom-thumb"  # 4 pixels per letter, so 16 letters fill the screen
FRAME_MS = 100
STEEPEST_EXTRA = 14  # the rider slows down here so there is time to read it
VIEW_CAPTION = 16  # frames for each of the three lines over the view

# Frames for the stats, the ride and the summit. All of it has to fit in 15 seconds.
LONG = (20, 78, 18)  # profile on its own
SHORT = (14, 62, 11)  # after the view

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

def climb(short, name, stage, date, km, avg, top, grades, heights, landmark, view):
    return struct(landmark = landmark, view = view, short = short, name = name, stage = stage, date = date, km = km, avg = avg, top = top, grades = grades, heights = heights)

# grades: percent for each km (the last one may be a part km). heights: pixels, one per column.
# view: a 48-frame animated picture.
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

def ride_columns(c, count):
    """The column the rider is on in each frame. The steepest km gets extra time."""
    steep = steepest_km(c)
    inside = [x for x in range(64) if km_index(c, x) == steep]
    path = []
    for i in range(count):
        x = i * 63 // (count - 1)
        if x in inside and x not in path:
            path += [x] * (STEEPEST_EXTRA // len(inside))
        path.append(x)
    return path

def between(left, right):
    return render.Box(width = 62, height = 6, child = render.Row(expanded = True, main_align = "space_between", children = [left, right]))

def countdown(c, today):
    """The date line as (left, right, colors)."""
    when = time.parse_time(c.date + "T12:00:00Z")
    days = rounded((when - time.parse_time(today + "T12:00:00Z")).hours / 24) if c.date >= today else -1
    date = when.format("Jan 2").upper()
    if days < 0:
        return date, "STAGE %d" % c.stage, GREY, GREY
    if days == 0:
        return "STAGE %d" % c.stage, "TODAY", WHITE, YELLOW
    return date, "%d DAY%s" % (days, "" if days == 1 else "S"), WHITE, YELLOW

def outlined(s, color):
    """Centered text with a dark edge, so it reads over any sky."""
    left = max(1, (65 - 4 * len(s)) // 2)
    layers = [at(left + dx, dy, text(s, "#000000")) for dx, dy in [(-1, 1), (1, 1), (0, 0), (0, 2)]]
    return render.Stack(children = layers + [at(left, 1, text(s, color))])

def view(c, today):
    left, right, _, color = countdown(c, today)
    captions = [outlined(c.short, WHITE), outlined(c.landmark, YELLOW), outlined(left + " " + right, WHITE if color == GREY else color)]
    return render.Stack(children = [
        render.Image(src = base64.decode(c.view)),
        render.Animation(children = [line for line in captions for _ in range(VIEW_CAPTION)]),
    ])

def profile(c, today, lengths, with_date):
    stats_frames, climb_frames, summit_frames = lengths
    ahead, bright, rider = columns(c, True), columns(c, False), sprite()
    title = text(c.short)
    stats = between(text("%sKM" % c.km), text("AVG %s%%" % c.avg))
    frames = [frame(c, title, stats, ahead, bright, rider, 0)] * stats_frames
    if with_date:
        left, right, left_color, right_color = countdown(c, today)
        date = between(text(left, left_color), text(right, right_color))
        frames += [frame(c, title, date, ahead, bright, rider, 0)] * stats_frames

    steep = steepest_km(c)
    drawn = {}
    for x in ride_columns(c, climb_frames):
        if x not in drawn:
            i = km_index(c, x)
            grade = text("%d%%" % rounded(c.grades[i]), shade(c.grades[i], False))
            label = text("STEEPEST KM", WHITE) if i == steep else text("KM %d" % (i + 1), GREY)
            drawn[x] = frame(c, title, between(label, grade), ahead, bright, rider, x)
        frames.append(drawn[x])
    top = between(text("SUMMIT", YELLOW), text("%dM" % c.top))
    frames += [frame(c, title, top, ahead, bright, rider, 63)] * summit_frames
    return render.Animation(children = frames)

def animation(c, today, style):
    if style == "view":
        return view(c, today)
    if style == "profile":
        return profile(c, today, LONG, True)
    return render.Sequence(children = [view(c, today), profile(c, today, SHORT, False)])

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
    return render.Root(delay = FRAME_MS, show_full_animation = True, child = animation(c, today, config.get("style") or "both"))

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
        schema.Dropdown(
            id = "style",
            name = "What to show",
            desc = "The view is what each climb is known for. The profile shows how steep it is.",
            icon = "eye",
            default = "both",
            options = [
                schema.Option(display = "View, then profile", value = "both"),
                schema.Option(display = "Just the view", value = "view"),
                schema.Option(display = "Just the profile", value = "profile"),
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
