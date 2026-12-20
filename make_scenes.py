import json, math, zipfile

SCALE = " .:-=+*#%@"
WIDTH, HEIGHT = 40, 14

def draw(func):
    rows = []
    for y in range(HEIGHT):
        chars = [SCALE[max(0, min(9, round(func(x, y) * 9)))] for x in range(WIDTH)]
        rows.append("".join(chars))
    return rows

def noise(x, y):
    return ((x * 73856093) ^ (y * 19349663)) % 100 / 100

def distance(x, y, cx, cy):
    return math.hypot((x - cx) / 2, y - cy)  # a character is twice as tall as it is wide

def sea(x, y):
    d = distance(x, y, 20, 3)
    if d < 1.8:
        return 1.0
    if y < 8:
        return 0.55 + 0.03 * y + max(0, 0.25 - d * 0.05)
    if abs(x - 20) <= 2 + (y - 8):
        return 0.8 if y % 2 == 0 else 0.55
    return 0.25 + 0.05 * ((x + y) % 3)

def tree(x, y):
    grain = 0.08 * noise(x, y)
    if distance(x, y, 20, 5) < 3.2:
        return 0.18 + grain
    if 19 <= x <= 21 and 8 <= y <= 10:
        return 0.08
    if y >= 11:
        return 0.3 + grain
    return 0.78 + grain

def mountains(x, y):
    d = distance(x, y, 14, 9)
    ridge = 10 - 4 * abs(math.sin(x / 5.5))
    if y >= ridge:
        return 0.1
    if d < 2.5:
        return 1.0
    return 0.35 + 0.06 * y + max(0, 0.3 - d * 0.03)

def lamp(x, y):
    light = 0.06 + 0.45 * math.exp(-distance(x, y, 20, 6) / 3)
    if 4 <= y <= 6 and abs(x - 20) <= (y - 3) * 2:
        return 0.95
    if 19 <= x <= 21 and 7 <= y <= 10:
        return 0.4
    if y >= 11:
        return light + 0.2
    return light

def night(x, y):
    if distance(x, y, 30, 3) < 1.6:
        return 0.95
    height = [5, 8, 6, 9, 4, 7, 8, 5][x // 5]
    if y >= HEIGHT - height:
        window = x % 5 in (1, 3) and y % 2 == 0
        return (0.7 if noise(x, y) > 0.35 else 0.25) if window else 0.02
    return 0.5 if noise(x, y) > 0.96 else 0.12

scenes = [
    {"description": "Sunny noon: the sun over the sea", "ev": 15, "iso": 100, "image": draw(sea)},
    {"description": "Cloudy day: a lone tree on a hill", "ev": 12, "iso": 200, "image": draw(tree)},
    {"description": "Sunset over the mountains", "ev": 10, "iso": 200, "image": draw(mountains)},
    {"description": "Evening in a room: only a lamp is on", "ev": 6, "iso": 400, "image": draw(lamp)},
    {"description": "Night: the moon over the city", "ev": 2, "iso": 800, "image": draw(night)},
]
with zipfile.ZipFile("SofiyaAniskevich_Darkroom.zip", "w") as z:
    z.writestr("scenes.json", json.dumps(scenes, ensure_ascii=False, indent=1))
for s in scenes:
    print(s["description"], s["ev"])
    print("\n".join(s["image"]))
