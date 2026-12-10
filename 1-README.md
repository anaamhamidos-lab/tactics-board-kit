# Tactics Board FC — video build kit

Builds the channel's board-style videos: 1080x1920 Shorts with an animated tactics board, spoken voice, word-synced captions, intro card and series chip. Used for both series: fan tactics and the drill series.

## What is in here

| Path | What it does |
|---|---|
| `engine.py` | The renderer. Reads a JSON spec, synthesizes the voice with edge-tts, draws the board frame by frame, encodes with ffmpeg. |
| `cover.py` | Builds the vertical cover from a frame of the finished video plus a headline. |
| `make_specs.py` | Fan-tactics specs (centre-backs split, counter-press, overlap vs underlap). |
| `make_specs2.py` | Second fan batch (third man run, 3 ways to beat a press, corners). |
| `make_specs3.py` | Drill specs (Double Y, triangle rotation, circle warm-up). |
| `specs/*.json` | One spec per video. These are the files you edit to make a new video. |
| `DRILLS_BRIEF.md` | Titles, descriptions, the eleven remaining drills, the rules. |
| `FAN_BRIEF.md` | The fan-tactics pack: numbers behind the direction, titles, descriptions, topic bank. |
| `tracking.csv` | 48-hour tracking sheet, one row per video. |

## One-time setup (any Linux box)

```bash
pip install edge-tts pillow numpy
ffmpeg -version    # any recent build with libx264 and aac
```

Fonts: the renderer uses `/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBlack.ttf` and `...CondensedBold.ttf` (Debian package `fonts-noto-core`). If a box lacks them, change `FONT_HEAD` and `FONT_BOLD` at the top of `engine.py`.

## Build drill number four

1. Write the spec. Copy an existing one and edit it:

```bash
cp specs/drill-double-y.json specs/drill-overlap.json
```

2. The spec format, scene by scene:

```json
{
  "slug": "drill-overlap",
  "format": "short",
  "voice": "en-US-AndrewNeural",
  "rate": "+4%",
  "accent": "#00E676",
  "scenes": [
    {"narration": "The overlap passing drill.", "card": "OVERLAP PASSING DRILL", "hold": 0.25},
    {"narration": "Four cones: pass, run, and a finish.",
     "view": [0.10, 0.14, 0.80, 0.86],
     "state": {"players": {"A1": [0.30, 0.72], "A2": [0.46, 0.50]}, "ball": [0.30, 0.72],
               "arrows": [{"id": "o1", "p0": [0.30, 0.72], "p1": [0.46, 0.50], "curve": 0.2, "team": "A"}]}},
    {"narration": "Want a drill broken down? Name it below.", "chip": "ONE DRILL A DAY",
     "state": {"players": {"A1": [0.30, 0.72]}, "ball": [0.30, 0.72]}}
  ]
}
```

- `narration` is both the spoken line and the caption. Keep it under 12 words.
- `card` on the first scene draws the big intro title instead of the board.
- `view` is a zoom window into the pitch, `[x0, y0, x1, y1]`, all 0..1. Vary it per scene for the camera push. Aspect is corrected automatically.
- `state.players` keys are `A1`..`A11` (blue) or `B1`..`B11` (red); the number after the letter is what the dot shows. Positions are 0..1, `y=0` is the far goal.
- `arrows` take `p0`, `p1`, `curve` (negative curves the other way) and `team` for the colour.
- `zones` are labelled rectangles, `labels` are floating tags.
- `chip` draws the series pill above the pitch.

3. Render:

```bash
python3 engine.py specs/drill-overlap.json out/drill-overlap
```

That writes `out/drill-overlap/video.mp4`. Voice lines are cached in `cache/` by text hash, so a re-render of the same script costs no network calls. First render of a new script takes 1-3 minutes.

4. Cover:

```bash
python3 cover.py out/drill-overlap/video.mp4 4.0 out/drill-overlap/cover.jpg "OVERLAP" "PASSING DRILL"
```

## Rules that must not drift

- Title: the drill's real name plus `| Football/Soccer`.
- First two seconds: the intro card naming the drill, and the voice saying it.
- One drill, one pattern, one second version, one coaching point, then the ask.
- The ask is in the description: "Want a specific drill broken down? Name it in the comments."
- No borrowed club name in a title. If a pattern is widely known by a club's name, put it in the description as "the pattern many academies call the X", never in the title.
- 18-25 seconds.
