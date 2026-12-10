"""Doodle story-video engine (vertical 1080x1920, Arabic subtitles, lip-sync from audio loudness).

A story is a small python file (see examples/) that defines:
    TITLE      = "اسم الحلقة"           # header text + end card
    AUDIO      = "story.mp3"            # path relative to the story file
    SPEAKERS   = {"S": ("سعد", (250,222,120)), ...}   # key -> (name, subtitle box colour)
    LAUGHERS   = {"S"}                  # speakers whose mouth moves on "X" (laughter) cues
    CUES       = [(t0, t1, "S", "النص"), ...]          # aligned transcript, "X" = laughter
    SCENES     = [(t0, t1, scene_fn), ...]             # scene_fn(img, pen, t, lt, boil) -> {} | {"shake":px,"flash":0..1}
    END_TEXT   = "تابعنا للمزيد"        # optional
    def setup(): ...                     # optional, runs after the engine loads (read engine.ARGS for custom flags)

Run:
    python engine.py STORY.py OUT.mp4 [--nosubs] [--names] [--from 10 --to 20] [custom flags...]
    python engine.py STORY.py OUT.png --stills 3,12.5,40,77     # contact sheet of frames, fast preview
"""
import sys, os, math, wave, subprocess, random, importlib.util
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doodle import *  # noqa: F401,F403
import doodle

sys.modules.setdefault("engine", sys.modules[__name__])  # story files do `from engine import *` -> same module, same state

W, H, FPS, SS = 1080, 1920, 24, 2
BOIL_FPS = 12          # line-boil redraw rate (hand-drawn jitter)
GROUND = 1450          # floor line y for full-body scenes
ARGS = sys.argv[1:]
S = None               # the loaded story module
_env = None
DUR = 0.0


# ---------------------------------------------------------------- timing helpers
def ease(a):
    a = max(0.0, min(1.0, a))
    return a * a * (3 - 2 * a)


def lerp(a, b, k):
    return a + (b - a) * k


def pop(t, t0, dur=0.18):
    """pop-in scale with overshoot: 0 before t0, ~1 after. Multiply bubble sizes / object scales by it."""
    k = (t - t0) / dur
    if k < 0:
        return 0.0
    if k >= 1:
        return 1.0
    return 0.4 + 0.6 * k + 0.25 * math.sin(math.pi * k)


def rms(t):
    i = int(t * FPS)
    return float(_env[i]) if 0 <= i < len(_env) else 0.0


def who(t):
    for a, b, sp, _ in S.CUES:
        if a <= t < b:
            return sp
    return None


def talking(sp, t):
    """mouth openness 0..1 for speaker sp at time t (0 when someone else is talking)."""
    w = who(t)
    if w == sp or (w == "X" and sp in getattr(S, "LAUGHERS", ())):
        return rms(t)
    return 0.0


def say(t, a, b):
    return a <= t < b


# ---------------------------------------------------------------- backgrounds
def bg_street(pen, cityx=0):
    for bx, bw, bh in [(-40, 220, 520), (200, 180, 380), (400, 260, 600), (690, 200, 420), (900, 230, 540)]:
        bx += cityx
        pen.poly([(bx, GROUND - bh), (bx + bw, GROUND - bh), (bx + bw, GROUND), (bx, GROUND)], PAPER, 4, SKETCH, amp=2)
        for wy in range(GROUND - bh + 40, GROUND - 80, 90):
            for wx in range(bx + 30, bx + bw - 40, 70):
                pen.line([(wx, wy), (wx + 34, wy), (wx + 34, wy + 44), (wx, wy + 44)], 3, SKETCH, amp=1.5, closed=True)
    pen.line([(0, GROUND), (1080, GROUND)], 6, INK)
    pen.line([(0, GROUND + 70), (1080, GROUND + 70)], 3, SKETCH)


def bg_room(pen):
    pen.line([(0, GROUND), (1080, GROUND)], 6, INK)
    pen.line([(700, 520), (960, 520), (960, 760), (700, 760)], 4, SKETCH, closed=True)
    pen.line([(830, 520), (830, 760)], 3, SKETCH)
    pen.line([(700, 640), (960, 640)], 3, SKETCH)
    pen.line([(120, 560), (330, 560), (330, 720), (120, 720)], 4, SKETCH, closed=True)
    pen.line([(150, 690), (220, 610), (260, 660), (300, 600)], 3, SKETCH)


def bg_cafe(pen):
    """ahwa: table + chairs + tea glasses."""
    pen.line([(0, GROUND), (1080, GROUND)], 6, INK)
    pen.poly([(380, 1180), (700, 1180), (690, 1210), (390, 1210)], (170, 120, 80), 5)
    pen.line([(540, 1210), (540, GROUND)], 8)
    for gx in (470, 610):
        pen.poly([(gx - 18, 1130), (gx + 18, 1130), (gx + 13, 1180), (gx - 13, 1180)], (200, 120, 60), 4)
    pen.line([(60, 400), (1020, 400)], 3, SKETCH)
    for lx in range(140, 1000, 220):
        pen.line([(lx, 400), (lx, 470)], 3, SKETCH)
        pen.poly(ell(lx, 490, 26, 22, 10), (255, 235, 150), 3, SKETCH)


def bg_speed(pen, col=(200, 40, 40), cx=540, cy=820, t=0.0):
    """radial speed-lines: use for reveals / shouts."""
    pen.poly([(0, 230), (1080, 230), (1080, 1560), (0, 1560)], (255, 235, 230), 0, amp=0)
    rot = t * 0.6
    for i in range(28):
        a = 2 * math.pi * i / 28 + rot
        pen.line([(cx + 260 * math.cos(a), cy + 260 * math.sin(a)), (cx + 1400 * math.cos(a), cy + 1400 * math.sin(a))], 14 if i % 2 else 6, col, amp=3)


def haha(pen, t, n=5, y0=380, word="ههههه"):
    r = random.Random(5)
    for i in range(n):
        k = (t * 0.9 + i / n) % 1
        xx = r.choice([170, 230, 850, 910]) + r.uniform(-30, 30)
        pen.text((xx + 20 * math.sin(t * 6 + i), y0 + 500 - k * 420), word, 56 + 10 * (i % 2), (200, 60, 60) if i % 2 else INK)


def label(pen, x, y, text, col=(250, 220, 90), size=48):
    """name plate under a character (intro only; keep off by default per user taste)."""
    w = font(size).getlength(ar(text)) + 50
    pen.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + 70), (x - w / 2, y + 70)], col, 5)
    pen.text((x, y + 37), text, size)


# ---------------------------------------------------------------- panels (clipped sub-canvases)
def panel(img, boil, box, drawfn, bgcol=PAPER, cam=(0, 0, 1.0)):
    """drawfn(p, pw, ph) draws in the panel's own coords (0..pw, 0..ph); result is clipped + pasted."""
    x0, y0, x1, y1 = box
    pw, ph = x1 - x0, y1 - y0
    sub = Image.new("RGB", (pw * SS, ph * SS), bgcol)
    p = Pen(sub, boil, SS, cam, center=(pw / 2, ph / 2))
    drawfn(p, pw, ph)
    img.paste(sub, (x0 * SS, y0 * SS))


def frame_box(pen, box, w=8):
    x0, y0, x1, y1 = box
    pen.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, INK, amp=1.5, closed=True)


def inset(img, pen, boil, box, drawfn, bgcol=PAPER):
    panel(img, boil, box, drawfn, bgcol)
    frame_box(pen, box)


def dark(p, pw, ph):
    p.poly([(0, 0), (pw, 0), (pw, ph), (0, ph)], (60, 60, 70), 0, amp=0)
    for i in range(8):
        p.line([(i * 140 - 40, 0), (i * 140 + 120, ph)], 3, (90, 90, 100))


def cream(p, pw, ph):
    p.poly([(0, 0), (pw, 0), (pw, ph), (0, ph)], (245, 240, 230), 0, amp=0)


def split(img, pen, boil, top, bottom, mid=885):
    """two stacked panels (phone calls, reactions). top/bottom are drawfn(p, pw, ph)."""
    panel(img, boil, (40, 250, 1040, mid - 10), top)
    panel(img, boil, (40, mid + 10, 1040, 1520), bottom)
    frame_box(pen, (40, 250, 1040, mid - 10))
    frame_box(pen, (40, mid + 10, 1040, 1520))


SHOUT = (255, 240, 120)


# ---------------------------------------------------------------- subtitles + chrome
def draw_sub(pen, t):
    cue = next((c for c in S.CUES if c[0] <= t < c[1]), None)
    if not cue:
        return
    a, b, sp, text = cue
    name, col = S.SPEAKERS.get(sp, ("", (230, 230, 230)))
    f = font(46)
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if f.getlength(ar(trial)) > 860 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    lines.append(cur)
    y0 = 1590
    hgt = 70 * len(lines) + 30
    wmax = max(f.getlength(ar(l)) for l in lines) + 80
    pen.poly([(540 - wmax / 2, y0), (540 + wmax / 2, y0), (540 + wmax / 2, y0 + hgt), (540 - wmax / 2, y0 + hgt)], col, 5, amp=1.2)
    for i, l in enumerate(lines):
        pen.text((540, y0 + 50 + i * 70), l, 46, INK if sp != "X" else (110, 110, 110))
    if name and "--names" in ARGS:
        nw = font(34).getlength(ar(name)) + 40
        x1 = 540 + wmax / 2 - 10
        pen.poly([(x1 - nw, y0 - 26), (x1, y0 - 26), (x1, y0 + 18), (x1 - nw, y0 + 18)], INK, 0, amp=0.8)
        pen.text((x1 - nw / 2, y0 - 3), name, 34, WHITE)


def render_frame(t):
    boil = int(t * BOIL_FPS)
    img = Image.new("RGB", (W * SS, H * SS), PAPER)
    st, en, fn = next((s for s in S.SCENES if s[0] <= t < s[1]), S.SCENES[-1])
    lt = t - st
    z = 1.0 + 0.07 * ease(lt / max(1, en - st)) + 0.025 * rms(t)   # slow push-in + beat punch
    pen = Pen(img, boil, SS, (0, 0, z))
    res = fn(img, pen, t, lt, boil) or {}
    out = img.resize((W, H), Image.LANCZOS)
    sh = res.get("shake", 0)
    if sh:
        r = random.Random(int(t * 100))
        out = out.transform(out.size, Image.AFFINE, (1, 0, r.uniform(-sh, sh), 0, 1, r.uniform(-sh, sh)), fillcolor=PAPER)
    fl = res.get("flash", 0)
    if fl:
        out = Image.blend(out, Image.new("RGB", out.size, WHITE), min(0.9, fl))
    hp = Pen(out, boil, 1)
    hp.poly([(0, 0), (1080, 0), (1080, 215), (0, 215)], PAPER, 0, amp=0)
    hp.text((540, 140), S.TITLE, 78, INK)
    tw = min(900, font(78).getlength(ar(S.TITLE)) + 60)
    hp.line([(540 - tw / 2, 205), (540 + tw / 2, 205)], 6, RED)
    if "--nosubs" not in ARGS:
        hp.poly([(0, 1548), (1080, 1548), (1080, 1920), (0, 1920)], PAPER, 0, amp=0)
        draw_sub(hp, t)
    if t > DUR - 1.0:
        k = ease((t - (DUR - 1.0)) / 0.35)
        out = Image.blend(out, Image.new("RGB", out.size, PAPER), 0.94 * k)
        hp = Pen(out, boil, 1)
        hp.text((540, 860), S.TITLE, 110 if len(S.TITLE) < 16 else 80)
        hp.text((540, 1010), getattr(S, "END_TEXT", "تابعنا للمزيد"), 60, (120, 120, 120))
    return out


# ---------------------------------------------------------------- loading + main
def _arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


def load(story_path):
    global S, _env, DUR
    story_path = os.path.abspath(story_path)
    base = os.path.dirname(story_path)
    spec = importlib.util.spec_from_file_location("story", story_path)
    S = importlib.util.module_from_spec(spec)
    sys.modules["story"] = S
    spec.loader.exec_module(S)
    S.AUDIO = os.path.join(base, S.AUDIO)
    os.makedirs(os.path.join(base, "work"), exist_ok=True)
    wav = os.path.join(base, "work", "audio16.wav")
    if not os.path.exists(wav) or os.path.getmtime(wav) < os.path.getmtime(S.AUDIO):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", S.AUDIO, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    w = wave.open(wav)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    DUR = len(x) / sr
    hop = sr // FPS
    env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    lo, hi = np.percentile(env, 20), np.percentile(env, 97)          # auto-level per recording
    env = np.clip((env - lo) / max(1e-4, hi - lo), 0, 1)
    _env = np.maximum(env, np.concatenate([[0], env[:-1]]) * 0.6)     # slight release, less jitter
    if hasattr(S, "setup"):
        S.setup()
    return S


def stills(times, outp, cols=4, w=360):
    h = int(w * H / W)
    rows = math.ceil(len(times) / cols)
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 10, rows * (h + 40) + 10), (255, 255, 255))
    lp = Pen(sheet, 0, 1, center=(0, 0))
    for i, t in enumerate(times):
        fr = render_frame(t).resize((w, h), Image.LANCZOS)
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 40)
        sheet.paste(fr, (x, y))
        lp.text((x + w / 2, y + h + 20), f"{t:.1f}s", 26, arabic=False)
    sheet.save(outp)
    print("wrote", outp)


def main():
    story, outp = ARGS[0], ARGS[1]
    load(story)
    if "--stills" in ARGS:
        stills([float(v) for v in _arg("--stills").split(",")], outp)
        return
    t0 = float(_arg("--from", 0))
    t1 = min(DUR, float(_arg("--to", DUR)))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", str(t0), "-t", str(t1 - t0), "-i", S.AUDIO, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", outp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    for i in range(n0, n1):
        t = i / FPS
        p.stdin.write(render_frame(t).tobytes())
        if (i - n0) % 240 == 0:
            print(f"{t:6.1f}s / {t1:.1f}s", flush=True)
    p.stdin.close()
    p.wait()
    print("wrote", outp)


if __name__ == "__main__":
    main()
