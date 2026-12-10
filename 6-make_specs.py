#!/usr/bin/env python3
"""Build video specs for Tactics Board FC board-style Shorts."""
import json, os, copy

OUT = "/tmp/fb2/specs"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- formations
A_433 = {  # team A, attacking upward (y=0 is opponent goal)
    "A1": [0.50, 0.94],
    "A2": [0.82, 0.72], "A3": [0.62, 0.80], "A4": [0.38, 0.80], "A5": [0.18, 0.72],
    "A6": [0.50, 0.66], "A8": [0.66, 0.55], "A10": [0.34, 0.55],
    "A7": [0.84, 0.38], "A9": [0.50, 0.30], "A11": [0.16, 0.38],
}
B_442 = {  # team B, attacking downward
    "B1": [0.50, 0.06],
    "B2": [0.84, 0.28], "B3": [0.62, 0.22], "B4": [0.38, 0.22], "B5": [0.16, 0.28],
    "B7": [0.88, 0.52], "B8": [0.60, 0.42], "B6": [0.40, 0.42], "B11": [0.10, 0.52],
    "B10": [0.44, 0.58], "B9": [0.56, 0.58],
}




def solo(players, over=None, **kw):
    d = {"players": merge(players, over or {})}
    d.update(kw)
    return d


def state(over):
    """Wrap flat position overrides into the engine's state schema."""
    base = merge(A_433, B_442)
    out = {"players": {}}
    for k, v in over.items():
        if k in ("ball", "arrows", "zones", "labels", "chip"):
            out[k] = v
        else:
            out["players"][k] = v
    base.update(out["players"])
    out["players"] = base
    return out


def merge(*ds):
    out = {}
    for d in ds:
        out.update(copy.deepcopy(d))
    return out


def arrow(i, p0, p1, curve=0.18, team="A"):
    return {"id": i, "p0": p0, "p1": p1, "curve": curve, "team": team}


def zone(i, rect, team="A", label=""):
    return {"id": i, "rect": rect, "team": team, "label": label}


def label(i, text, at, team="N"):
    return {"id": i, "text": text, "at": at, "team": team}


def spec(slug, scenes, accent="#00E676", fmt="short"):
    return {"slug": slug, "format": fmt, "voice": "en-US-AndrewNeural", "rate": "+6%",
            "accent": accent, "scenes": scenes}


# ---------------------------------------------------------------- 1. CB split
cb_split = [
    {
        "narration": "Watch a goal kick. The two centre-backs walk away from each other.",
        "view": [0.05, 0.55, 0.95, 1.0],
        "state": state({
            "A1": [0.50, 0.95], "A3": [0.68, 0.90], "A4": [0.32, 0.90],
            "A2": [0.86, 0.74], "A5": [0.14, 0.74],
            "A6": [0.50, 0.68], "A8": [0.64, 0.58], "A10": [0.36, 0.58],
            "B9": [0.40, 0.76], "B10": [0.60, 0.76],
            "ball": [0.50, 0.96],
            "arrows": [arrow("s1", [0.58, 0.88], [0.68, 0.90], 0.05, "A"),
                       arrow("s2", [0.42, 0.88], [0.32, 0.90], 0.05, "A")],
        }),
    },
    {
        "narration": "That gap is the point. It pulls the two strikers apart.",
        "view": [0.05, 0.55, 0.95, 1.0],
        "state": state({
            "A1": [0.50, 0.95], "A3": [0.70, 0.90], "A4": [0.30, 0.90],
            "A2": [0.86, 0.74], "A5": [0.14, 0.74],
            "A6": [0.50, 0.68], "A8": [0.64, 0.58], "A10": [0.36, 0.58],
            "B9": [0.34, 0.74], "B10": [0.66, 0.74],
            "ball": [0.50, 0.96],
            "zones": [zone("z1", [0.34, 0.62, 0.66, 0.84], "N", "THE GAP")],
            "arrows": [arrow("s1", [0.58, 0.88], [0.70, 0.90], 0.05, "A"),
                       arrow("s2", [0.42, 0.88], [0.30, 0.90], 0.05, "A")],
        }),
    },
    {
        "narration": "Now the keeper has a free man, straight through the middle.",
        "view": [0.05, 0.45, 0.95, 1.0],
        "state": state({
            "A1": [0.50, 0.95], "A3": [0.70, 0.90], "A4": [0.30, 0.90],
            "A2": [0.86, 0.74], "A5": [0.14, 0.74],
            "A6": [0.50, 0.66], "A8": [0.64, 0.56], "A10": [0.36, 0.56],
            "B9": [0.34, 0.74], "B10": [0.66, 0.74],
            "ball": [0.50, 0.90],
            "zones": [zone("z1", [0.34, 0.62, 0.66, 0.84], "N", "THE GAP")],
            "arrows": [arrow("p1", [0.50, 0.94], [0.50, 0.68], 0.0, "A")],
        }),
    },
    {
        "narration": "One touch out wide, and the full-back is free.",
        "view": [0.0, 0.35, 1.0, 0.95],
        "state": state({
            "A1": [0.50, 0.95], "A3": [0.70, 0.90], "A4": [0.30, 0.90],
            "A2": [0.90, 0.70], "A5": [0.10, 0.70],
            "A6": [0.50, 0.66], "A8": [0.64, 0.56], "A10": [0.36, 0.56],
            "B9": [0.34, 0.74], "B10": [0.66, 0.74],
            "ball": [0.50, 0.68],
            "arrows": [arrow("p2", [0.52, 0.66], [0.88, 0.68], 0.25, "A")],
        }),
    },
    {
        "narration": "Two passes, and the press is already behind the ball.",
        "view": [0.0, 0.15, 1.0, 0.85],
        "state": state({
            "A1": [0.50, 0.95], "A3": [0.70, 0.90], "A4": [0.30, 0.90],
            "A2": [0.90, 0.62], "A5": [0.10, 0.70],
            "A6": [0.50, 0.66], "A8": [0.64, 0.50], "A10": [0.36, 0.50],
            "A7": [0.90, 0.40],
            "B9": [0.34, 0.74], "B10": [0.66, 0.74],
            "ball": [0.90, 0.62],
            "arrows": [arrow("p3", [0.88, 0.62], [0.90, 0.42], 0.1, "A")],
            "labels": [label("l1", "PRESS BEATEN", [0.5, 0.30], "N")],
        }),
    },
    {
        "narration": "Split the centre-backs, and you beat the press before it starts.",
        "view": [0.0, 0.10, 1.0, 0.95],
        "chip": "ONE TACTIC A DAY",
        "state": state({
            "A1": [0.50, 0.95], "A3": [0.70, 0.90], "A4": [0.30, 0.90],
            "A2": [0.90, 0.62], "A5": [0.10, 0.70],
            "A6": [0.50, 0.66], "A8": [0.64, 0.50], "A10": [0.36, 0.50],
            "A7": [0.90, 0.40],
            "B9": [0.34, 0.74], "B10": [0.66, 0.74],
            "ball": [0.90, 0.62],
        }),
    },
]

# ---------------------------------------------------------------- 2. counter-press
cp = [
    {
        "narration": "Lose the ball, and most teams drop back.",
        "view": [0.08, 0.28, 0.92, 0.80],
        "state": state({
            "A6": [0.50, 0.72], "A8": [0.62, 0.62], "A10": [0.38, 0.62],
            "A7": [0.82, 0.46], "A9": [0.50, 0.42], "A11": [0.18, 0.46],
            "ball": [0.46, 0.56],
            "arrows": [arrow("d1", [0.48, 0.60], [0.50, 0.74], 0.1, "A"),
                       arrow("d2", [0.44, 0.60], [0.40, 0.74], 0.1, "A")],
        }),
    },
    {
        "narration": "The best teams do the opposite. They hunt it back.",
        "view": [0.08, 0.28, 0.92, 0.80],
        "state": state({
            "A6": [0.46, 0.60], "A8": [0.58, 0.54], "A10": [0.38, 0.56],
            "A7": [0.78, 0.44], "A9": [0.48, 0.40], "A11": [0.20, 0.46],
            "ball": [0.46, 0.56],
            "arrows": [arrow("h1", [0.50, 0.70], [0.47, 0.58], 0.1, "A"),
                       arrow("h2", [0.62, 0.60], [0.50, 0.57], -0.15, "A"),
                       arrow("h3", [0.36, 0.62], [0.43, 0.58], 0.15, "A")],
        }),
    },
    {
        "narration": "The first five seconds decide everything.",
        "view": [0.10, 0.30, 0.90, 0.78],
        "state": state({
            "A6": [0.46, 0.58], "A8": [0.54, 0.53], "A10": [0.40, 0.54],
            "A7": [0.78, 0.44], "A9": [0.48, 0.40], "A11": [0.20, 0.46],
            "ball": [0.46, 0.56],
            "zones": [zone("z1", [0.30, 0.44, 0.66, 0.66], "A", "5 SECONDS")],
            "labels": [label("l1", "3v2", [0.48, 0.72], "N")],
        }),
    },
    {
        "narration": "Three players close the nearest pass at once.",
        "view": [0.14, 0.32, 0.86, 0.76],
        "state": state({
            "A6": [0.47, 0.57], "A8": [0.52, 0.52], "A10": [0.42, 0.53],
            "A7": [0.78, 0.44], "A9": [0.48, 0.40], "A11": [0.20, 0.46],
            "B8": [0.54, 0.60], "B6": [0.40, 0.62],
            "ball": [0.46, 0.56],
            "zones": [zone("z1", [0.30, 0.44, 0.66, 0.66], "A", "5 SECONDS")],
            "arrows": [arrow("c1", [0.52, 0.52], [0.55, 0.59], 0.2, "A"),
                       arrow("c2", [0.42, 0.53], [0.38, 0.60], -0.2, "A")],
        }),
    },
    {
        "narration": "The trigger is a heavy touch, or a pass into the back foot.",
        "view": [0.14, 0.32, 0.86, 0.76],
        "state": state({
            "A6": [0.47, 0.57], "A8": [0.52, 0.52], "A10": [0.42, 0.53],
            "A7": [0.78, 0.44], "A9": [0.48, 0.40], "A11": [0.20, 0.46],
            "B8": [0.54, 0.60], "B6": [0.40, 0.62],
            "ball": [0.46, 0.56],
            "zones": [zone("z1", [0.30, 0.44, 0.66, 0.66], "A", "5 SECONDS")],
            "labels": [label("l3", "TRIGGER", [0.46, 0.72], "N")],
        }),
    },
    {
        "narration": "Win it there, and the goal is four passes away.",
        "view": [0.05, 0.10, 0.95, 0.80],
        "chip": "ONE TACTIC A DAY",
        "state": state({
            "A6": [0.47, 0.57], "A8": [0.52, 0.52], "A10": [0.42, 0.53],
            "A7": [0.78, 0.44], "A9": [0.48, 0.40], "A11": [0.20, 0.46],
            "B8": [0.54, 0.60], "B6": [0.40, 0.62],
            "ball": [0.47, 0.57],
            "arrows": [arrow("g1", [0.48, 0.55], [0.50, 0.42], 0.0, "A"),
                       arrow("g2", [0.50, 0.40], [0.26, 0.34], 0.2, "A")],
            "labels": [label("l2", "GOAL IN 4 PASSES", [0.5, 0.20], "N")],
        }),
    },
]

# ---------------------------------------------------------------- 3. overlap vs underlap
CAST = {
    "A1": [0.50, 0.94], "A3": [0.66, 0.86], "A4": [0.36, 0.86],
    "A11": [0.13, 0.55], "A5": [0.13, 0.76], "A9": [0.36, 0.34],
    "B1": [0.50, 0.05], "B3": [0.40, 0.22], "B4": [0.62, 0.22], "B2": [0.20, 0.44],
}
VW = [0.0, 0.18, 0.80, 0.98]

ov = [
    {
        "narration": "The overlap is the run outside the winger.",
        "view": VW,
        "state": solo(CAST, ball=[0.13, 0.55],
                      arrows=[arrow("o1", [0.13, 0.74], [0.07, 0.40], -0.28, "A")]),
    },
    {
        "narration": "The underlap is the run inside him.",
        "view": VW,
        "state": solo(CAST, ball=[0.13, 0.55],
                      arrows=[arrow("u1", [0.13, 0.74], [0.28, 0.42], 0.30, "A")]),
    },
    {
        "narration": "Both drag the full-back, and both open the same channel.",
        "view": VW,
        "state": solo(CAST, {"A5": [0.24, 0.62], "B2": [0.16, 0.40]}, ball=[0.13, 0.55],
                      zones=[zone("z1", [0.04, 0.30, 0.34, 0.56], "N", "CHANNEL")]),
    },
    {
        "narration": "Go outside, and the cross comes in early.",
        "view": VW,
        "state": solo(CAST, {"A5": [0.07, 0.38], "A9": [0.38, 0.28]}, ball=[0.07, 0.38],
                      arrows=[arrow("x1", [0.08, 0.38], [0.36, 0.26], 0.35, "A")]),
    },
    {
        "narration": "Go inside, and the cutback finds the late runner.",
        "view": VW,
        "state": solo(CAST, {"A5": [0.26, 0.34], "A9": [0.42, 0.26]}, ball=[0.26, 0.34],
                      zones=[zone("z2", [0.32, 0.18, 0.60, 0.38], "A", "CUTBACK")],
                      arrows=[arrow("x2", [0.27, 0.35], [0.42, 0.26], 0.2, "A")]),
    },
    {
        "narration": "So which one would you rather defend? Tell me below.",
        "view": VW,
        "chip": "ONE TACTIC A DAY",
        "state": solo(CAST, {"A5": [0.26, 0.34], "A9": [0.42, 0.26]}, ball=[0.26, 0.34],
                      zones=[zone("z2", [0.32, 0.18, 0.60, 0.38], "A", "CUTBACK")]),
    },
]

for slug, scenes in [("cb-split", cb_split), ("counter-press", cp), ("overlap-underlap", ov)]:
    with open(os.path.join(OUT, f"{slug}.json"), "w") as f:
        json.dump(spec(slug, scenes), f, indent=1)
    print("wrote", slug, len(scenes), "scenes")
