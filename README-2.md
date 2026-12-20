# 📷 Darkroom

**A console game about photo exposure.** You get a scene with a description and its brightness, set the aperture and the shutter time, and the program "develops" the photo as ASCII art, shows it in red (like in a real darkroom) and tells you what to change to get a perfect exposure.

A mini-project for the course *Programming in Python* (Faculty of Biochemistry, Biophysics and Biotechnology, Jagiellonian University). Author: **Sofiya Aniskevich**, 2026. The code is under 100 lines and uses only the standard library.

---

## Table of contents

- [How the game looks](#how-the-game-looks)
- [Requirements and running](#requirements-and-running)
- [How to play](#how-to-play)
- [What exposure is](#what-exposure-is)
- [How it works in the code](#how-it-works-in-the-code)
- [Modules used](#modules-used)
- [Your own scenes](#your-own-scenes)
- [Limitations and plans](#limitations-and-plans)

---

## How the game looks

![Game diagram](docs/game_diagram.png)

1. The program picks a scene from a file (description, brightness **EV**, film sensitivity **ISO**, ASCII image).
2. You type the **aperture** and the **time**, e.g. `8 1/60`.
3. The program computes the exposure error: `scene EV − settings EV`.
4. The photo is exposed according to the error and printed in red.
5. You get a rating and advice. Then the next round starts.

### Example

Scene: *Cloudy day: a lone tree on a hill* (EV 12, film ISO 200).

Input `8 1/128` gives a perfect exposure:

```text
#%%%%##########%%%%%#########%%%%%######
#%##%###%#%#####%%##%#####%#%%%###%#####
#%%###########%%%#:::::%%##%%###%%%##%%%
%%%#####%##%###%:::::::::##%##%%##%%%###
##%#%##%#%####:::::::::::::%###%%%#%#%##
##%####%%#%%#%:::::::::::::%#%####%###%#
%#%#%%%%####%%:::::::::::::##%##%##%####
######%%#%%%%%##:::::::::###%%######%###
##%##########%#%##:::::####%%#%##%####%#
%%#####%#%%####%%##...%%%#%###%###%####%
#%#%######%%#%#%%%#...%####%#%%##%%#%%##
----------------------------------------
----------------------------------------
----------------------------------------
Your settings give EV 12.0, the scene needed EV 12.
Perfect exposure!
```

Input `8 1/32` overexposes the photo by two stops:

```text
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@=====@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@=========@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@=============@@@@@@@@@@@@@
@@@@@@@@@@@@@@=============@@@@@@@@@@@@@
@@@@@@@@@@@@@@=============@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@=========@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@=====@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@:::@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@:::@@@@@@@@@@@@@@@@@@
****************************************
****************************************
****************************************
Your settings give EV 10.0, the scene needed EV 12.
Too bright (error: 2 stops). Change one of: aperture f/16.0, or time 1/128
```

---

## Requirements and running

- Python 3.8 or newer
- a terminal with ANSI colours (Linux, macOS, Windows Terminal)
- no external libraries, nothing to install

The files must be in one folder and have the same main name:

```text
darkroom/
├── SofiyaAniskevich_Darkroom.py    # the game
└── SofiyaAniskevich_Darkroom.zip   # archive with scenes (scenes.json inside)
```

Run:

```bash
python3 SofiyaAniskevich_Darkroom.py
```

### Options

| Option | Default | Description |
|---|---|---|
| `--tolerance N` | `1` | how many stops of error still count as a "Good photo" (`0` = only a perfect exposure) |
| `--file PATH` | `.zip` next to the script | a different archive with scenes |
| `--help` | | list of options |

```bash
python3 SofiyaAniskevich_Darkroom.py --tolerance 0
python3 SofiyaAniskevich_Darkroom.py --file my_scenes.zip --tolerance 2
```

The tolerance changes only the **rating and the message**, not how the photo looks.

---

## How to play

Type the aperture and the time, separated by a space:

| Input | Meaning |
|---|---|
| `8 1/60` | f/8, time 1/60 s |
| `5.6 1/125` | f/5.6, time 1/125 s (a comma works too: `5,6`) |
| `4 0.5` | f/4, time half a second |
| `11 2` | f/11, time 2 seconds |

Ranges: aperture **1–32**, time **1/8000 s – 30 s**. Fractions must have the form `1/n`; other times are typed as decimals. If the input is wrong, the program asks again.

ISO is given by the scene (like in a film camera, where the ISO comes with the loaded roll).

### Ratings

| Error | Message |
|---|---|
| 0 stops | *Perfect exposure!* |
| within the tolerance | *Good photo, a bit too bright/dark* + how to make it perfect |
| outside the tolerance | *Too bright/dark* + what to change |

---

## What exposure is

**Exposure** is the amount of light that reaches the film. Three parameters control it:

| Parameter | What it is | Price of more light | Typical range | One stop |
|---|---|---|---|---|
| **ISO** | sensitivity of the film | more grain (noise) | about 100–6400 | ×2 (100, 200, 400, ...) |
| **Aperture (f)** | size of the hole in the lens, small number = big hole | less sharpness | f/1.4–f/22 (1–32 in the game) | ×√2 (1.4; 2; 2.8; ...) |
| **Shutter time** | how long the light reaches the film | blurred motion and hand shake | 1/8000 s – 30 s | ×2 (1/1000, 1/500, 1/250, ...) |

A **stop** is a change of the amount of light by half or by two times. A photo that is too dark is underexposed, and one that is too bright is overexposed, because the bright areas merge into white.

---

## How it works in the code

### Formulas

```text
settings EV = log2(f² / t) − log2(ISO / 100)
error       = scene EV − settings EV      (positive = too bright, negative = too dark)
```

- The light on the film is proportional to `t / f²`, and the base-2 logarithm turns it into stops, because one stop is a doubling.
- Subtracting `log2(ISO/100)` accounts for the film sensitivity (ISO 100 is the reference).
- **EV** is a position on the scale and a **stop** is the unit (a difference of 1 EV).

### Developing the photo

Each character of the image (scale `" .:-=+*#%@"`) is turned into an amount of light with gamma 2.2, multiplied by `2 ** error`, clipped to 1 (this is overexposure) and turned back into a character:

```python
light = (SCALE.index(char) / 9) ** 2.2 * 2 ** error
new += SCALE[round(min(light, 1) ** (1 / 2.2) * 9)]
```

Gamma is needed because a character stands for brightness as seen by the eye, while doubling the light works on the physical scale. Example: `@` with an error of −1 becomes `#`.

### Advice on what to change

The function `message` computes new settings: the time changes `2×` per stop and the aperture by `√2`. It offers only the options that are within the range of the game.

---

## Modules used

The project meets the course requirements: an element of group **X** and one module from each of groups **A–D**.

| Group | Element | Use |
|---|---|---|
| X | generator `next_scenes` | endless supply of scenes in random order (`random.shuffle` + `yield from`) |
| X | context manager `red_light` | turns on ANSI red while the photo is printed, and `finally` always turns it off |
| A | `argparse`, `pathlib` | options `--file` and `--tolerance`; the archive with scenes next to the script |
| B | `re` | recognising the player's input (`re.fullmatch` with two groups: aperture and time) |
| C | `math`, `random` | logarithm and gamma; shuffling scenes |
| D | `zipfile`, `json` | scenes in an archive, in the file `scenes.json` |

---

## Your own scenes

The `.zip` archive must contain a file `scenes.json` with a list of scenes:

```json
[
  {
    "description": "Cloudy day: a lone tree on a hill",
    "ev": 12,
    "iso": 200,
    "image": ["line 1 (characters from the scale)", "line 2", "..."]
  }
]
```

- `ev`: brightness of the scene (e.g. sunny noon ≈ 15, night ≈ 2),
- `iso`: film sensitivity for this scene,
- `image`: a list of strings with the picture. Use only characters from the scale `" .:-=+*#%@"` (space = black, `@` = white). All lines should have the same length (14 lines of 40 characters in this project).

The default scenes (5 of them: sunny noon, cloudy day, sunset, evening in a room, night) were generated with the script `make_scenes.py`, they are not made from photos.

---

## Limitations and plans

**Limitations**

- only 5 scenes and 10 brightness levels,
- the scenes do not come from real photos,
- the model takes into account only the amount of light, without depth of field, motion blur and grain, so two sets of settings with the same EV give an identical photo,
- ISO is fixed for a scene,
- a time given as a fraction must have the numerator 1 (e.g. type `3/4` as `0.75`).

**Ideas for further development**

- [ ] real photos converted to ASCII,
- [ ] more scenes,
- [ ] simulation of depth of field and motion blur,
- [ ] variable ISO and simulated grain,
- [ ] difficulty levels and scoring.
