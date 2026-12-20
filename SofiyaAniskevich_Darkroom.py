import argparse, json, math, random, re, zipfile
from contextlib import contextmanager
from pathlib import Path

SCALE = " .:-=+*#%@"  # from the darkest to the brightest character
INSTRUCTIONS = """=== DARKROOM ===
Set up the camera so that the photo is exposed correctly.
 EV: brightness of the scene. Too much light = too bright photo, too little = too dark.
 ISO: sensitivity of the film in the camera. It is given and you cannot change it.
 aperture (f): the hole in the lens: 2, 2.8, 4, 5.6, 8, 11, 16.
               Bigger number = smaller hole = less light.
 time: how long the light gets in, e.g. 1/125 (short) or 2 (two seconds).
 1 stop = twice as much or half as much light. One stop less light is given by the
 next aperture (8 -> 11) or by half the time (1/60 -> 1/125).
Type after a space: aperture time, e.g. 8 1/60 (good for EV 12 and ISO 100)"""

@contextmanager
def red_light():
    print("\033[31m", end="")  # in a darkroom only red light is on
    try:
        yield
    finally:
        print("\033[0m", end="")

def next_scenes(scenes):
    while True:  # when the scenes run out, shuffle them again
        random.shuffle(scenes)
        yield from scenes

def load(path):
    with zipfile.ZipFile(path) as archive:
        return json.loads(archive.read("scenes.json").decode("utf-8"))

def settings_ev(f, t, iso):
    return math.log2(f ** 2 / t) - math.log2(iso / 100)

def expose(image, error):
    result = []
    for row in image:
        new = ""
        for char in row:
            light = (SCALE.index(char) / 9) ** 2.2 * 2 ** error  # one stop = 2x light
            new += SCALE[round(min(light, 1) ** (1 / 2.2) * 9)]  # gamma like in a camera
        result.append(new)
    return result

def time_text(t):
    return f"1/{round(1 / t)}" if t < 1 else f"{t:.2g} s"

def message(error, f, t, tolerance):
    stops = round(error)
    if stops == 0:
        return "Perfect exposure!"
    direction = "bright" if stops > 0 else "dark"
    new_f, new_t = f * 2 ** (stops / 2), t / 2 ** stops
    options = []
    if 1 <= new_f <= 32:
        options.append(f"aperture f/{new_f:.1f}")
    if 1 / 8000 <= new_t <= 30:
        options.append(f"time {time_text(new_t)}")
    good = abs(stops) <= tolerance
    rating = f"Good photo, a bit too {direction}" if good else f"Too {direction}"
    change = "To make it perfect, change" if good else "Change"
    advice = f"{change} one of: " + ", or ".join(options) if options else f"{change} aperture and time at once."
    return f"{rating} (error: {abs(stops)} stops). {advice}"

def ask():
    while True:
        entry = input("Settings (aperture time): ").replace(",", ".")
        m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s+(1/[1-9]\d*|\d+(?:\.\d+)?)\s*", entry)
        if m:
            numerator, _, denominator = m[2].partition("/")
            f, t = float(m[1]), float(numerator) / float(denominator or 1)
            if 1 <= f <= 32 and 0 < t <= 30:
                return f, t
        print("Enter: aperture (1-32) and time (1/8000 to 30 s), e.g. 8 1/60.")

def main():
    parser = argparse.ArgumentParser(description="Darkroom: a game about photo exposure")
    parser.add_argument("--file", default=Path(__file__).with_suffix(".zip"), help="archive with scenes")
    parser.add_argument("--tolerance", type=int, default=1, help="allowed error in stops")
    args = parser.parse_args()
    scenes = next_scenes(load(args.file))
    print(INSTRUCTIONS)
    print(f"A photo is good when the error is at most {args.tolerance} stop(s).")
    while True:
        scene = next(scenes)
        print(f"\nScene: {scene['description']}\nScene brightness: EV {scene['ev']}, film ISO {scene['iso']}")
        f, t = ask()
        ev = settings_ev(f, t, scene["iso"])
        print(f"Read: f/{f:g}, time {time_text(t)}.")
        print(f"Your settings give EV {ev:.1f}, the scene needed EV {scene['ev']}.")
        with red_light():
            print("\n".join(expose(scene["image"], scene["ev"] - ev)))
        print(message(scene["ev"] - ev, f, t, args.tolerance))
        if not input("\nNext round? (y/n): ").strip().lower().startswith("y"):
            break

if __name__ == "__main__":
    main()
