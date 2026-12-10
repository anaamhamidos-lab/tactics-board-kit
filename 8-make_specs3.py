#!/usr/bin/env python3
"""Batch 3: drill series (Onside-shaped, our diagrams, our voice)."""
import json, math, os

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
    return {"slug": slug, "format": "short", "voice": "en-US-AndrewNeural", "rate": "+4%",
            "accent": accent, "scenes": scenes}


# ---------------------------------------------------------------- 1. double Y
Y = {
    "A1": [0.50, 0.86], "A2": [0.50, 0.68], "A3": [0.30, 0.52], "A4": [0.70, 0.52],
    "A5": [0.20, 0.28], "A6": [0.80, 0.28],
}
double_y = [
    {"narration": "The Double Y passing drill.", "card": "DOUBLE Y PASSING DRILL", "hold": 0.25},
    {"narration": "Six cones, in the shape of a Y.", "view": [0.08, 0.12, 0.92, 0.98],
     "state": st(Y, ball=[0.50, 0.86])},
    {"narration": "Pass out, and follow your pass.", "view": [0.08, 0.12, 0.92, 0.98],
     "state": st(Y, {"A1": [0.50, 0.68], "A2": [0.30, 0.52]}, ball=[0.30, 0.52],
                 arrows=[arrow("y1", [0.50, 0.86], [0.30, 0.52], 0.2, "A"),
                         arrow("y2", [0.50, 0.84], [0.50, 0.70], 0.05, "A")])},
    {"narration": "Then the same again, up the other side.", "view": [0.08, 0.12, 0.92, 0.98],
     "state": st(Y, {"A1": [0.50, 0.68], "A2": [0.30, 0.52], "A3": [0.20, 0.28]}, ball=[0.20, 0.28],
                 arrows=[arrow("y3", [0.30, 0.52], [0.20, 0.28], 0.2, "A"),
                         arrow("y4", [0.28, 0.50], [0.48, 0.66], -0.1, "A")])},
    {"narration": "Second version: one touch, and the whole thing speeds up.", "view": [0.08, 0.12, 0.92, 0.98],
     "state": st(Y, {"A1": [0.50, 0.68], "A2": [0.30, 0.52], "A3": [0.20, 0.28]}, ball=[0.50, 0.68],
                 arrows=[arrow("y5", [0.50, 0.68], [0.70, 0.52], -0.2, "A"),
                         arrow("y6", [0.70, 0.52], [0.80, 0.28], -0.2, "A")])},
    {"narration": "Coaching point: first touch away from the cone, every time.",
     "view": [0.08, 0.12, 0.92, 0.98], "chip": "ONE DRILL A DAY",
     "state": st(Y, {"A1": [0.50, 0.68], "A2": [0.30, 0.52], "A3": [0.20, 0.28]}, ball=[0.50, 0.68],
                 zones=[zone("z1", [0.22, 0.18, 0.44, 0.40], "N", "FIRST TOUCH")])},
    {"narration": "Want a drill broken down? Name it below.",
     "view": [0.05, 0.10, 0.95, 1.0], "chip": "ONE DRILL A DAY",
     "state": st(Y, ball=[0.50, 0.86])},
]

# ---------------------------------------------------------------- 2. Ajax triangle
T = {
    "A1": [0.50, 0.82], "A2": [0.28, 0.52], "A3": [0.72, 0.52],
    "A4": [0.50, 0.30], "A5": [0.20, 0.22], "A6": [0.80, 0.22],
}
ajax = [
    {"narration": "The Ajax triangle passing drill.", "card": "AJAX TRIANGLE PASSING DRILL", "hold": 0.25},
    {"narration": "Three cones, one triangle, and two players up top.", "view": [0.10, 0.14, 0.90, 0.94],
     "state": st(T, ball=[0.50, 0.82])},
    {"narration": "Play round the corner, and rotate into the space.", "view": [0.10, 0.14, 0.90, 0.94],
     "state": st(T, {"A1": [0.28, 0.52], "A2": [0.50, 0.82]}, ball=[0.72, 0.52],
                 arrows=[arrow("a1", [0.50, 0.82], [0.72, 0.52], 0.25, "A"),
                         arrow("a2", [0.50, 0.80], [0.30, 0.54], 0.15, "A")])},
    {"narration": "The pass goes to the third man, not back where it came from.",
     "view": [0.10, 0.14, 0.90, 0.94],
     "state": st(T, {"A1": [0.28, 0.52], "A2": [0.50, 0.82], "A3": [0.50, 0.30]}, ball=[0.50, 0.30],
                 arrows=[arrow("a3", [0.72, 0.52], [0.50, 0.30], -0.2, "A")])},
    {"narration": "Second version: one touch round the corner.", "view": [0.10, 0.14, 0.90, 0.94],
     "state": st(T, {"A1": [0.28, 0.52], "A2": [0.50, 0.82], "A3": [0.50, 0.30]}, ball=[0.28, 0.52],
                 arrows=[arrow("a4", [0.28, 0.52], [0.50, 0.30], 0.2, "A"),
                         arrow("a5", [0.50, 0.32], [0.72, 0.52], -0.2, "A")])},
    {"narration": "Keep it under two touches, or it stops being a drill.", "view": [0.10, 0.14, 0.90, 0.94],
     "chip": "ONE DRILL A DAY",
     "state": st(T, {"A1": [0.28, 0.52], "A2": [0.50, 0.82], "A3": [0.50, 0.30]}, ball=[0.28, 0.52],
                 zones=[zone("z1", [0.20, 0.44, 0.80, 0.60], "N", "TWO TOUCHES MAX")])},
    {"narration": "Want a drill broken down? Name it below.",
     "view": [0.06, 0.10, 0.94, 0.98], "chip": "ONE DRILL A DAY",
     "state": st(T, ball=[0.50, 0.82])},
]

# ---------------------------------------------------------------- 3. circle warm-up
def ring(n, cx, cy, r):
    out = {}
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        out[f"A{i+1}"] = [round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)]
    return out


C = ring(8, 0.5, 0.5, 0.34)
C["A9"] = [0.5, 0.5]
circle = [
    {"narration": "The circle passing warm-up.", "card": "CIRCLE PASSING WARM-UP", "hold": 0.25},
    {"narration": "Eight players on a circle, one in the middle.", "view": [0.10, 0.10, 0.90, 0.90],
     "state": st(C, ball=[C["A1"][0], C["A1"][1]])},
    {"narration": "Pass to the middle, and get it back on the move.", "view": [0.10, 0.10, 0.90, 0.90],
     "state": st(C, {"A9": [0.52, 0.46]}, ball=[0.52, 0.46],
                 arrows=[arrow("r1", [C["A1"][0], C["A1"][1]], [0.52, 0.46], 0.1, "A"),
                         arrow("r2", [0.52, 0.46], [C["A3"][0], C["A3"][1]], -0.1, "A")])},
    {"narration": "Everyone follows their pass, so nobody stands still.", "view": [0.10, 0.10, 0.90, 0.90],
     "state": st(C, {"A9": [0.46, 0.54]}, ball=[C["A3"][0], C["A3"][1]],
                 arrows=[arrow("r3", [C["A3"][0], C["A3"][1]], [0.46, 0.54], 0.1, "A")])},
    {"narration": "Second version: two balls, and now they have to think.", "view": [0.10, 0.10, 0.90, 0.90],
     "state": st(C, {"A9": [0.46, 0.54]}, ball=[0.46, 0.54],
                 zones=[zone("z1", [0.36, 0.36, 0.64, 0.64], "N", "TWO BALLS")])},
    {"narration": "Want a drill broken down? Name it below.",
     "view": [0.06, 0.06, 0.94, 0.94], "chip": "ONE DRILL A DAY",
     "state": st(C, ball=[C["A1"][0], C["A1"][1]])},
]

for slug, scenes in [("drill-double-y", double_y), ("drill-ajax", ajax), ("drill-circle", circle)]:
    with open(os.path.join(OUT, f"{slug}.json"), "w") as f:
        json.dump(spec(slug, scenes), f, indent=1)
    print("wrote", slug, len(scenes))
