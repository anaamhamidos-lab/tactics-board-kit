#!/usr/bin/env python3
"""Batch 2: Onside-shaped videos (named tactic card, camera push, one mechanism, 3 ways)."""
import json, os, copy

OUT = "/tmp/fb2/specs"
os.makedirs(OUT, exist_ok=True)


def arrow(i, p0, p1, curve=0.18, team="A"):
    return {"id": i, "p0": p0, "p1": p1, "curve": curve, "team": team}


def zone(i, rect, team="A", label=""):
    return {"id": i, "rect": rect, "team": team, "label": label}


def label(i, text, at, team="N"):
    return {"id": i, "text": text, "at": at, "team": team}


def st(players, over=None, **kw):
    p = dict(players)
    if over:
        p.update(over)
    d = {"players": p}
    d.update(kw)
    return d


def spec(slug, scenes, accent="#00E676"):
    return {"slug": slug, "format": "short", "voice": "en-US-AndrewNeural", "rate": "+6%",
            "accent": accent, "scenes": scenes}


# ---------------------------------------------------------------- A. third man run
TM = {
    "A1": [0.50, 0.94], "A2": [0.78, 0.80], "A3": [0.60, 0.86], "A4": [0.40, 0.86], "A5": [0.22, 0.80],
    "A6": [0.50, 0.66], "A8": [0.66, 0.56], "A10": [0.34, 0.56],
    "B1": [0.50, 0.06], "B6": [0.46, 0.52], "B8": [0.62, 0.50], "B4": [0.40, 0.34], "B3": [0.62, 0.34],
}
third_man = [
    {"narration": "The third man run.", "card": "THE THIRD MAN RUN", "hold": 0.25},
    {"narration": "Two players pass. The third one is the point.",
     "view": [0.14, 0.28, 0.88, 0.80],
     "state": st(TM, ball=[0.50, 0.66],
                 arrows=[arrow("p1", [0.50, 0.66], [0.66, 0.56], 0.15, "A")])},
    {"narration": "The ball goes forward, and comes straight back into space.",
     "view": [0.14, 0.28, 0.88, 0.80],
     "state": st(TM, ball=[0.66, 0.56],
                 arrows=[arrow("p2", [0.66, 0.56], [0.46, 0.50], 0.25, "A")])},
    {"narration": "The defender follows the ball, not the runner.",
     "view": [0.14, 0.28, 0.88, 0.80],
     "state": st(TM, {"B6": [0.52, 0.54], "B8": [0.60, 0.52]}, ball=[0.46, 0.50],
                 arrows=[arrow("d1", [0.46, 0.52], [0.50, 0.54], 0.1, "B")],
                 zones=[zone("z1", [0.26, 0.40, 0.46, 0.62], "N", "SPACE")])},
    {"narration": "So the third man arrives free, facing forward.",
     "view": [0.10, 0.22, 0.92, 0.82],
     "state": st(TM, {"A10": [0.34, 0.44], "B6": [0.52, 0.54], "B8": [0.60, 0.52]},
                 ball=[0.34, 0.44],
                 arrows=[arrow("r1", [0.34, 0.56], [0.34, 0.44], 0.0, "A")],
                 labels=[label("l1", "THIRD MAN", [0.34, 0.30], "N")])},
    {"narration": "Where would you use it? Tell me below.",
     "view": [0.06, 0.16, 0.94, 0.88], "chip": "ONE TACTIC A DAY",
     "state": st(TM, {"A10": [0.34, 0.44], "B6": [0.52, 0.54], "B8": [0.60, 0.52]},
                 ball=[0.34, 0.44],
                 labels=[label("l1", "THIRD MAN", [0.34, 0.30], "N")])},
]

# ---------------------------------------------------------------- B. 3 ways to beat a press
BP = {
    "A1": [0.50, 0.94], "A3": [0.66, 0.88], "A4": [0.34, 0.88],
    "A2": [0.84, 0.74], "A5": [0.16, 0.74], "A6": [0.50, 0.70],
    "B9": [0.42, 0.74], "B10": [0.58, 0.74], "B6": [0.34, 0.60], "B8": [0.66, 0.60],
}
beat_press = [
    {"narration": "Three ways to beat a press.", "card": "3 WAYS TO BEAT A PRESS", "hold": 0.25},
    {"narration": "One. Split the centre-backs and play through the middle.",
     "view": [0.04, 0.55, 0.96, 1.0],
     "state": st(BP, {"A3": [0.70, 0.90], "A4": [0.30, 0.90]}, ball=[0.50, 0.94],
                 arrows=[arrow("o1", [0.50, 0.92], [0.50, 0.72], 0.0, "A")],
                 zones=[zone("z1", [0.34, 0.62, 0.66, 0.84], "N", "THE GAP")])},
    {"narration": "Two. Bounce it off the striker, and go long.",
     "view": [0.02, 0.30, 0.98, 0.95],
     "state": st(BP, {"A3": [0.70, 0.90], "A4": [0.30, 0.90], "A9": [0.50, 0.34]}, ball=[0.50, 0.70],
                 arrows=[arrow("o2", [0.50, 0.70], [0.50, 0.36], 0.05, "A"),
                         arrow("o3", [0.50, 0.36], [0.80, 0.42], 0.2, "A")])},
    {"narration": "Three. Skip it. Keeper to full-back, and away.",
     "view": [0.02, 0.30, 0.98, 0.98],
     "state": st(BP, {"A3": [0.70, 0.90], "A4": [0.30, 0.90], "A2": [0.88, 0.60], "A9": [0.50, 0.34]},
                 ball=[0.50, 0.94],
                 arrows=[arrow("o4", [0.54, 0.92], [0.86, 0.62], 0.3, "A")])},
    {"narration": "The press only works if you play where they want.",
     "view": [0.0, 0.15, 1.0, 0.95],
     "state": st(BP, {"A3": [0.70, 0.90], "A4": [0.30, 0.90], "A2": [0.88, 0.52], "A9": [0.50, 0.34]},
                 ball=[0.88, 0.52],
                 zones=[zone("z2", [0.30, 0.58, 0.70, 0.82], "B", "WHERE THEY WANT IT")])},
    {"narration": "Which one does your team use? Tell me below.",
     "view": [0.0, 0.10, 1.0, 1.0], "chip": "ONE TACTIC A DAY",
     "state": st(BP, {"A3": [0.70, 0.90], "A4": [0.30, 0.90], "A2": [0.88, 0.52], "A9": [0.50, 0.34]},
                 ball=[0.88, 0.52])},
]

# ---------------------------------------------------------------- C. corners
CN = {
    "A1": [0.50, 0.94], "A3": [0.62, 0.86], "A4": [0.38, 0.86],
    "A9": [0.30, 0.22], "A6": [0.44, 0.28], "A8": [0.56, 0.30], "A5": [0.12, 0.10],
    "B1": [0.50, 0.05], "B3": [0.46, 0.14], "B4": [0.56, 0.14], "B6": [0.40, 0.20], "B8": [0.62, 0.22],
}
corners = [
    {"narration": "Why corners create goals.", "card": "WHY CORNERS CREATE GOALS", "hold": 0.25},
    {"narration": "A corner is not a cross. It is a block, and a second run.",
     "view": [0.0, 0.0, 0.80, 0.45],
     "state": st(CN, ball=[0.12, 0.10],
                 zones=[zone("z1", [0.34, 0.10, 0.70, 0.34], "N", "THE BLOCK")])},
    {"narration": "One player attacks the near post and drags the keeper.",
     "view": [0.0, 0.0, 0.80, 0.45],
     "state": st(CN, {"A9": [0.40, 0.15], "B1": [0.44, 0.12]}, ball=[0.12, 0.10],
                 arrows=[arrow("c1", [0.12, 0.10], [0.40, 0.15], 0.2, "A"),
                         arrow("c2", [0.30, 0.22], [0.40, 0.16], -0.15, "A")])},
    {"narration": "The second run arrives late, at the penalty spot.",
     "view": [0.0, 0.0, 0.85, 0.50],
     "state": st(CN, {"A9": [0.40, 0.15], "B1": [0.44, 0.12], "A8": [0.54, 0.30]}, ball=[0.40, 0.15],
                 arrows=[arrow("c3", [0.40, 0.16], [0.52, 0.28], 0.25, "A")],
                 labels=[label("l1", "LATE RUN", [0.56, 0.38], "N")])},
    {"narration": "That is why the ball goes near post, not far.",
     "view": [0.0, 0.0, 0.90, 0.55], "chip": "ONE TACTIC A DAY",
     "state": st(CN, {"A9": [0.40, 0.15], "B1": [0.44, 0.12], "A8": [0.54, 0.28]}, ball=[0.40, 0.15],
                 zones=[zone("z2", [0.34, 0.10, 0.50, 0.24], "A", "NEAR POST")])},
]

for slug, scenes in [("third-man", third_man), ("beat-press", beat_press), ("corners", corners)]:
    with open(os.path.join(OUT, f"{slug}.json"), "w") as f:
        json.dump(spec(slug, scenes), f, indent=1)
    print("wrote", slug, len(scenes))
