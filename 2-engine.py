#!/usr/bin/env python3
"""Tactics Board FC renderer: animated tactics-board video from a JSON spec.

Spec:
{
  "slug": "counter-press", "format": "short"|"long",
  "voice": "en-US-AndrewNeural", "rate": "+6%",
  "brand": "TACTICS BOARD FC", "accent": "#00E676",
  "scenes": [
     {"narration": "spoken line, also the on-screen caption",
      "hold": 0.35,
      "view": [x0,y0,x1,y1],            # optional zoom window into the pitch
      "chip": "ONE TACTIC A DAY",        # optional pill above the pitch
      "state": {"players": {"A1": [x,y]}, "ball": [x,y],
                "arrows": [{"id","p0","p1","curve","team"}],
                "zones":  [{"id","rect":[x0,y0,x1,y1],"team","label"}],
                "labels": [{"id","text","at","team"}]}}
  ]
}
Normalized coords: x 0..1 left->right, y 0..1 top->bottom (own goal at bottom).
"""
import json, math, os, subprocess, sys, asyncio, tempfile, shutil, time, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_HEAD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBlack.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"

FPS = 30
TEAM = {"A": (58, 120, 255), "B": (255, 66, 84), "N": (255, 208, 64)}
FULL = (0.0, 0.0, 1.0, 1.0)
CACHE = "/tmp/fb2/cache"


def hexc(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def lerp(a, b, p):
    return (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)


# ---------------------------------------------------------------- audio
def _synth_blocking(text, voice, rate, path, tries=4):
    import edge_tts
    last = None
    for i in range(tries):
        try:
            asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(path))
            if os.path.getsize(path) > 1000:
                return
        except Exception as e:
            last = e
        time.sleep(1.5 + 1.5 * i)
    raise RuntimeError(f"tts failed: {last}")


def _estimate_words(text, dur):
    toks = [t for t in text.split() if t]
    weights = []
    for t in toks:
        w = len(t) + 1.0
        if t.endswith((",", ".", "?", "!", ";", ":")):
            w += 3.0
        weights.append(w)
    tot = sum(weights) or 1.0
    words, acc = [], 0.0
    for t, w in zip(toks, weights):
        d = dur * w / tot
        words.append({"w": t, "start": acc, "dur": d})
        acc += d
    return words


def synth_line(text, voice, rate, path):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5(f"{voice}|{rate}|{text}".encode()).hexdigest()[:20]
    npz = os.path.join(CACHE, key + ".npz")
    if os.path.exists(npz):
        z = np.load(npz, allow_pickle=True)
        return z["pcm"], float(z["dur"]), json.loads(str(z["words"]))
    last = None
    for v in [voice, "en-US-GuyNeural", voice]:
        try:
            _synth_blocking(text, v, rate, path, tries=2)
            last = None
            break
        except Exception as e:
            last = e
            time.sleep(4)
    if last is not None:
        raise RuntimeError(f"tts failed: {last}")
    wav = path.replace(".mp3", ".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ar", "44100",
                    "-ac", "1", "-c:a", "pcm_s16le", wav], check=True)
    import wave as wv
    with wv.open(wav) as w:
        n = w.getnframes()
        dur = n / 44100.0
        pcm = np.frombuffer(w.readframes(n), dtype=np.int16).copy()
    words = _estimate_words(text, dur)
    np.savez_compressed(npz, pcm=pcm, dur=dur, words=json.dumps(words))
    return pcm, dur, words


# ---------------------------------------------------------------- layout
def layout(fmt):
    if fmt == "short":
        return {"W": 1080, "H": 1920, "pitch": (168, 300, 912, 1442),
                "cap": (70, 1466, 1010, 1700), "cap_size": 68, "cap_lines": 3,
                "brand_y": 96, "brand_size": 34}
    return {"W": 1920, "H": 1080, "pitch": (90, 60, 800, 1020),
            "cap": (860, 260, 1850, 880), "cap_size": 78, "cap_lines": 6,
            "brand_y": 40, "brand_size": 32}


def pitch_layer(L, scale=2):
    """Full pitch drawn at scale x the on-screen pitch size."""
    px0, py0, px1, py1 = L["pitch"]
    pw, ph = px1 - px0, py1 - py0
    W2, H2 = pw * scale, ph * scale
    img = Image.new("RGB", (W2, H2), (28, 78, 50))
    d = ImageDraw.Draw(img)
    stripes = 12
    for i in range(stripes):
        y0 = H2 * i / stripes
        c = (26, 74, 48) if i % 2 == 0 else (31, 86, 56)
        d.rectangle([0, y0, W2, H2 * (i + 1) / stripes], fill=c)
    line = (236, 244, 240)
    lw = max(3, int(W2 * 0.0045))
    d.rectangle([0, 0, W2 - 1, H2 - 1], outline=line, width=lw)
    d.line([0, H2 / 2, W2, H2 / 2], fill=line, width=lw)
    r = W2 * 0.13
    cx, cy = W2 / 2, H2 / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=line, width=lw)
    d.ellipse([cx - lw, cy - lw, cx + lw, cy + lw], fill=line)
    bw, bh = W2 * 0.58, H2 * 0.15
    d.rectangle([cx - bw / 2, H2 - bh, cx + bw / 2, H2], outline=line, width=lw)
    d.rectangle([cx - bw / 2, 0, cx + bw / 2, bh], outline=line, width=lw)
    gbw, gbh = W2 * 0.28, H2 * 0.06
    d.rectangle([cx - gbw / 2, H2 - gbh, cx + gbw / 2, H2], outline=line, width=lw)
    d.rectangle([cx - gbw / 2, 0, cx + gbw / 2, gbh], outline=line, width=lw)
    d.rectangle([cx - W2 * 0.07, H2 - 6, cx + W2 * 0.07, H2], fill=(206, 216, 210))
    d.rectangle([cx - W2 * 0.07, 0, cx + W2 * 0.07, 6], fill=(206, 216, 210))
    return img


def background(L):
    W, H = L["W"], L["H"]
    img = Image.new("RGB", (W, H), (10, 15, 26))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 4):
        f = y / H
        d.rectangle([0, y, W, y + 4], fill=(int(10 + 6 * f), int(15 + 8 * f), int(26 + 12 * f)))
    return img


def inside(L, q, r=0):
    px0, py0, px1, py1 = L["pitch"]
    return px0 - r <= q[0] <= px1 + r and py0 - r <= q[1] <= py1 + r


def pt(L, p, view=FULL):
    vx0, vy0, vx1, vy1 = view
    px0, py0, px1, py1 = L["pitch"]
    x = (p[0] - vx0) / max(1e-6, (vx1 - vx0))
    y = (p[1] - vy0) / max(1e-6, (vy1 - vy0))
    return (px0 + x * (px1 - px0), py0 + y * (py1 - py0))


def bezier(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]))
    return out


def draw_arrow(ov, L, arrow, prog, view):
    p0, p1 = pt(L, arrow["p0"], view), pt(L, arrow["p1"], view)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1
    curve = arrow.get("curve", 0.18)
    ctrl = ((p0[0] + p1[0]) / 2 - dy / ln * ln * curve, (p0[1] + p1[1]) / 2 + dx / ln * ln * curve)
    pts = [x for x in bezier(p0, ctrl, p1) if inside(L, x, 0)]
    if len(pts) < 3:
        return
    k = max(2, int(len(pts) * prog))
    pts = pts[:k]
    col = TEAM.get(arrow.get("team", "A"), TEAM["A"])
    d = ImageDraw.Draw(ov)
    d.line(pts, fill=col + (238,), width=10, joint="curve")
    if prog > 0.9 and len(pts) > 3:
        tip = pts[-1]
        ang = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
        sz = 28
        d.polygon([tip, (tip[0] - sz * math.cos(ang - 0.45), tip[1] - sz * math.sin(ang - 0.45)),
                   (tip[0] - sz * math.cos(ang + 0.45), tip[1] - sz * math.sin(ang + 0.45))],
                  fill=col + (245,))


def draw_zone(ov, L, zone, alpha, view):
    a, b = pt(L, (zone["rect"][0], zone["rect"][1]), view), pt(L, (zone["rect"][2], zone["rect"][3]), view)
    col = TEAM.get(zone.get("team", "B"), TEAM["B"])
    d = ImageDraw.Draw(ov)
    d.rectangle([a[0], a[1], b[0], b[1]], fill=col + (int(52 * alpha),),
                outline=col + (int(210 * alpha),), width=5)
    if zone.get("label"):
        f = ImageFont.truetype(FONT_BOLD, 30)
        tw = d.textlength(zone["label"], font=f)
        d.text(((a[0] + b[0]) / 2 - tw / 2, a[1] + 10), zone["label"], font=f,
               fill=col + (int(255 * alpha),))


def draw_players(img, L, state, prev, p, t_local, view):
    d = ImageDraw.Draw(img)
    px0, py0, px1, py1 = L["pitch"]
    zoom = 1.0 / max(1e-6, (view[2] - view[0]))
    r = max(18, int((px1 - px0) * 0.030 * min(zoom, 1.7)))
    fnum = ImageFont.truetype(FONT_BOLD, int(r * 1.05))
    cur = state.get("players", {}) or {}
    old = (prev.get("players", {}) or {}) if prev else {}
    for pid, pos in cur.items():
        team = pid[0]
        base = old.get(pid, pos)
        q = lerp(pt(L, base, view), pt(L, pos, view), p)
        if not inside(L, q, r * 0.4):
            continue
        alpha = 1.0 if (pid in old or prev is None) else min(1.0, t_local / 0.35)
        col = TEAM.get(team, TEAM["A"])
        rr = int(r * (0.7 + 0.3 * alpha))
        d.ellipse([q[0] - rr + 3, q[1] - rr + 5, q[0] + rr + 3, q[1] + rr + 5], fill=(0, 0, 0))
        d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col,
                  outline=(255, 255, 255), width=3)
        num = pid[1:]
        tw = d.textlength(num, font=fnum)
        d.text((q[0] - tw / 2, q[1] - r * 0.62), num, font=fnum, fill=(255, 255, 255))


def draw_ball(img, L, state, prev, p, view):
    cur = state.get("ball")
    if not cur:
        return
    old = (prev or {}).get("ball", cur)
    q = lerp(pt(L, old, view), pt(L, cur, view), p)
    if not inside(L, q, 4):
        return
    # never let the ball sit on top of a dot: offset it so both stay readable
    for pid, pos in (state.get("players", {}) or {}).items():
        pq = pt(L, pos, view)
        if abs(pq[0] - q[0]) < 20 and abs(pq[1] - q[1]) < 20:
            q = (q[0] + 20, q[1] - 16)
            break
    d = ImageDraw.Draw(img)
    r = 18
    d.ellipse([q[0] - r + 3, q[1] - r + 4, q[0] + r + 3, q[1] + r + 4], fill=(0, 0, 0))
    d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(255, 255, 255), outline=(18, 22, 28), width=2)
    d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=(18, 22, 28))


def wrap_words(draw, words, font, maxw):
    lines, cur = [], []
    for w in words:
        trial = " ".join([x["w"] for x in cur] + [w["w"]])
        if draw.textlength(trial, font=font) > maxw and cur:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def draw_caption(img, L, words, t_local, accent, scale=1.0):
    if not words:
        return
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = L["cap"]
    maxw = (x1 - x0) * scale
    size = int(L["cap_size"] * scale)
    while size > 30:
        f = ImageFont.truetype(FONT_HEAD, size)
        lines = wrap_words(d, words, f, maxw)
        lh = size * 1.12
        if len(lines) <= L["cap_lines"] and len(lines) * lh <= (y1 - y0):
            break
        size -= 4
    f = ImageFont.truetype(FONT_HEAD, size)
    lh = size * 1.12
    total_h = len(lines) * lh
    start_y = y0 + ((y1 - y0) - total_h) / 2
    idx = -1
    for i, w in enumerate(words):
        if t_local >= w["start"] - 0.05:
            idx = i
    flat = [w for ln in lines for w in ln]
    for li, ln in enumerate(lines):
        lw = sum(d.textlength(w["w"] + " ", font=f) for w in ln)
        x = x0 + ((x1 - x0) - lw) / 2
        y = start_y + li * lh
        for w in ln:
            gi = flat.index(w)
            col = accent if gi == idx else ((255, 255, 255) if gi < idx else (148, 160, 176))
            d.text((x + 3, y + 5), w["w"], font=f, fill=(0, 0, 0))
            d.text((x, y), w["w"], font=f, fill=col)
            x += d.textlength(w["w"] + " ", font=f)


def draw_card(img, L, text, accent):
    d = ImageDraw.Draw(img)
    W, H = L["W"], L["H"]
    maxw = W * 0.86
    size = 132 if L["W"] < 1500 else 118
    while size > 48:
        f = ImageFont.truetype(FONT_HEAD, size)
        lines = wrap_words(d, [{"w": w} for w in text.split()], f, maxw)
        if len(lines) <= 3:
            break
        size -= 6
    f = ImageFont.truetype(FONT_HEAD, size)
    lh = size * 1.08
    total = len(lines) * lh
    y = (H - total) / 2 - (60 if L["W"] < 1500 else 0)
    for ln in lines:
        txt = " ".join(w["w"] for w in ln)
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2 + 4, y + 6), txt, font=f, fill=(0, 0, 0))
        d.text(((W - tw) / 2, y), txt, font=f, fill=(255, 255, 255))
        y += lh
    d.rounded_rectangle([W / 2 - 70, y + 40, W / 2 + 70, y + 52], radius=6, fill=accent)


def draw_brand(img, L, brand, accent):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_BOLD, L["brand_size"])
    tw = d.textlength(brand, font=f)
    cx = L["W"] / 2
    y = L["brand_y"]
    h = L["brand_size"]
    left, right = cx - tw / 2 - 46, cx + tw / 2 + 26
    d.rounded_rectangle([left, y - 14, right, y + h + 14], radius=(h + 28) / 2,
                        fill=(18, 26, 38), outline=(70, 84, 104), width=2)
    d.rounded_rectangle([left + 16, y + h * 0.18, left + 24, y + h * 0.82], radius=4, fill=accent)
    d.text((left + 38, y), brand, font=f, fill=(232, 240, 250))


def draw_chip(img, L, text, accent):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_BOLD, 40)
    tw = d.textlength(text, font=f)
    cx = L["W"] / 2
    yy = L["pitch"][1] - 96
    d.rounded_rectangle([cx - tw / 2 - 34, yy - 14, cx + tw / 2 + 34, yy + 62],
                        radius=38, fill=accent)
    d.text((cx - tw / 2, yy), text, font=f, fill=(8, 14, 22))


# ---------------------------------------------------------------- build
def build(spec_path, outdir, preview=None):
    spec = json.load(open(spec_path))
    L = layout(spec.get("format", "short"))
    W, H = L["W"], L["H"]
    accent = hexc(spec.get("accent", "#00E676"))
    voice = spec.get("voice", "en-US-AndrewNeural")
    rate = spec.get("rate", "+6%")
    brand = spec.get("brand", "TACTICS BOARD FC")
    os.makedirs(outdir, exist_ok=True)
    tmp = tempfile.mkdtemp(dir=outdir)
    scenes = spec["scenes"]

    audio_parts, durs, words_all = [], [], []
    for i, sc in enumerate(scenes):
        pcm, dur, words = synth_line(sc["narration"], voice, rate, os.path.join(tmp, f"l{i}.mp3"))
        audio_parts.append(pcm)
        durs.append(max(dur + sc.get("hold", 0.4), sc.get("min_dur", 1.3)))
        words_all.append(words)
    total = sum(durs)
    chunks = []
    for pcm, d in zip(audio_parts, durs):
        chunks.append(pcm)
        pad_n = int(d * 44100) - len(pcm)
        if pad_n > 0:
            chunks.append(np.zeros(pad_n, dtype=np.int16))
    full = np.concatenate(chunks)
    wavpath = os.path.join(tmp, "voice.wav")
    import wave as wv
    with wv.open(wavpath, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(full.tobytes())

    bg = background(L)
    pfull = pitch_layer(L, scale=2)
    px0, py0, px1, py1 = L["pitch"]
    pw, ph = px1 - px0, py1 - py0
    PW2, PH2 = pfull.size
    nframes = int(total * FPS)
    if preview:
        nframes = min(nframes, preview)
    out = os.path.join(outdir, "preview.mp4" if preview else "video.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wavpath,
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
           "-t", f"{nframes / FPS:.3f}", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    starts, acc = [], 0.0
    for d in durs:
        starts.append(acc)
        acc += d

    def scene_at(t):
        for i in range(len(durs) - 1, -1, -1):
            if t >= starts[i] - 1e-6:
                return i
        return 0

    def view_of(i):
        return tuple(scenes[i].get("view", FULL))

    for fi in range(nframes):
        t = fi / FPS
        si = scene_at(t)
        sc = scenes[si]
        prev = scenes[si - 1].get("state") if si > 0 else None
        t_local = t - starts[si]
        p = ease(t_local / max(0.45, durs[si] * 0.55))
        pv = view_of(si - 1) if si > 0 else view_of(0)
        cv = view_of(si)
        view = tuple(pv[k] + (cv[k] - pv[k]) * p for k in range(4))
        # keep the pitch's aspect ratio so circles stay round
        vw, vh = view[2] - view[0], view[3] - view[1]
        target = pw / ph
        if vw / max(1e-6, vh) < target:
            nw = vh * target
            cx = (view[0] + view[2]) / 2
            vx0, vx1 = cx - nw / 2, cx + nw / 2
            vy0, vy1 = view[1], view[3]
        else:
            nh = vw / target
            cy = (view[1] + view[3]) / 2
            vx0, vx1 = view[0], view[2]
            vy0, vy1 = cy - nh / 2, cy + nh / 2
        vx0 = max(0.0, vx0); vy0 = max(0.0, vy0)
        vx1 = min(1.0, vx1); vy1 = min(1.0, vy1)
        box = (int(vx0 * PW2), int(vy0 * PH2), int(vx1 * PW2), int(vy1 * PH2))
        box = (max(0, box[0]), max(0, box[1]), min(PW2, box[2]), min(PH2, box[3]))
        if sc.get("card"):
            img = bg.copy()
            draw_card(img, L, sc["card"], accent)
            draw_brand(img, L, brand, accent)
            if fi < 6:
                img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, fi / 6)
            if fi > nframes - 10:
                img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), (fi - (nframes - 10)) / 10)
            proc.stdin.write(img.tobytes())
            continue
        img = bg.copy()
        tile = pfull.crop(box).resize((pw, ph), Image.BILINEAR)
        img.paste(tile, (px0, py0))
        st = sc.get("state", {}) or {}
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for z in st.get("zones", []) or []:
            draw_zone(ov, L, z, min(1.0, t_local / 0.4), view)
        for a in st.get("arrows", []) or []:
            had = bool(prev and any(x.get("id") == a.get("id") for x in (prev.get("arrows") or [])))
            draw_arrow(ov, L, a, 1.0 if had else min(1.0, t_local / 0.55), view)
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        draw_players(img, L, st, prev, p, t_local, view)
        draw_ball(img, L, st, prev, p, view)
        d2 = ImageDraw.Draw(img)
        for lb in st.get("labels", []) or []:
            q = pt(L, lb["at"], view)
            f = ImageFont.truetype(FONT_HEAD, 44)
            tw = d2.textlength(lb["text"], font=f)
            col = TEAM.get(lb.get("team", "N"), TEAM["N"])
            d2.rounded_rectangle([q[0] - tw / 2 - 16, q[1] - 32, q[0] + tw / 2 + 16, q[1] + 32],
                                 radius=10, fill=(6, 10, 18))
            d2.text((q[0] - tw / 2, q[1] - 28), lb["text"], font=f, fill=col)
        draw_brand(img, L, brand, accent)
        if sc.get("chip"):
            draw_chip(img, L, sc["chip"], accent)
        draw_caption(img, L, words_all[si], t_local, accent, sc.get("cap_scale", 1.0))
        if fi < 6:
            img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, fi / 6)
        if fi > nframes - 10:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), (fi - (nframes - 10)) / 10)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    proc.wait()
    shutil.rmtree(tmp, ignore_errors=True)
    return out, total


if __name__ == "__main__":
    spec = sys.argv[1]
    outdir = sys.argv[2]
    prev = int(sys.argv[3]) if len(sys.argv) > 3 else None
    p, total = build(spec, outdir, prev)
    print(json.dumps({"out": p, "duration": round(total, 2)}))
