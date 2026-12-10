"""Doodle-style drawing kit: wobbly hand-drawn lines + characters + props."""
import math, random, os
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

INK = (25, 25, 25)
WHITE = (255, 255, 255)
PAPER = (250, 249, 245)
SKETCH = (170, 170, 170)
GOLD = (236, 186, 40)
PANTS = (45, 48, 66)
RED = (205, 45, 45)
DARKRED = (110, 25, 30)
BLUE = (70, 120, 195)
GREEN = (95, 165, 90)
HUMMER = (40, 40, 44)
GLASS = (160, 185, 205)
PINK = (245, 160, 160)

# Fonts: first existing candidate wins (macOS, Windows, Linux). Override with env DOODLE_FONT / DOODLE_FONT_LATIN.
_WINF = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
_AR_FONTS = [
    ("/System/Library/Fonts/GeezaPro.ttc", 1),                      # macOS, Geeza Pro Bold
    (os.path.join(_WINF, "arialbd.ttf"), 0),                         # Windows, Arial Bold (has Arabic)
    (os.path.join(_WINF, "tahomabd.ttf"), 0),
    (os.path.join(_WINF, "segoeuib.ttf"), 0),
    ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 0),
    ("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf", 0),   # Linux
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
]
_LATIN_FONTS = [
    ("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", 0),
    (os.path.join(_WINF, "ARLRDBD.TTF"), 0),                         # Arial Rounded MT Bold (Office)
    (os.path.join(_WINF, "arialbd.ttf"), 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
]


def _pick(env, cands):
    if os.environ.get(env):
        return os.environ[env], 0
    for path, idx in cands:
        if os.path.exists(path):
            return path, idx
    raise FileNotFoundError(f"No font found; set {env} to a .ttf with Arabic glyphs (e.g. Arial Bold)")


FONT_PATH, FONT_INDEX = _pick("DOODLE_FONT", _AR_FONTS)
LATIN_PATH, LATIN_INDEX = _pick("DOODLE_FONT_LATIN", _LATIN_FONTS)
_fonts = {}


def font(size, latin=False):
    k = (size, latin)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(LATIN_PATH, size, index=LATIN_INDEX) if latin else ImageFont.truetype(FONT_PATH, size, index=FONT_INDEX)
    return _fonts[k]


_DIG = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def ar(text):
    text = text.translate(_DIG).replace("…", "..").replace(":", "").replace("(", "").replace(")", "").replace("!", "")
    return get_display(arabic_reshaper.reshape(text.strip()))


class Pen:
    """Draws in final-pixel coords; internally supersampled by ss."""

    def __init__(self, img, boil, ss=2, cam=(0, 0, 1.0), center=(540, 960)):
        self.ccx, self.ccy = center
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.boil = boil
        self.n = 0
        self.ss = ss
        self.cam = cam  # (cx_shift, cy_shift, zoom) about canvas center

    def rng(self):
        self.n += 1
        return random.Random(self.boil * 7919 + self.n * 104729)

    def tp(self, p):
        cx, cy, z = self.cam
        x = (p[0] - self.ccx) * z + self.ccx + cx
        y = (p[1] - self.ccy) * z + self.ccy + cy
        return (x * self.ss, y * self.ss)

    def _wobble(self, pts, amp, closed):
        if len(pts) < 2:
            return pts
        dense = []
        seq = pts + [pts[0]] if closed else pts
        for a, b in zip(seq, seq[1:]):
            L = math.dist(a, b)
            k = max(1, int(L / 16))
            for i in range(k):
                t = i / k
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        if not closed:
            dense.append(seq[-1])
        r = self.rng()
        fx, fy = r.uniform(0.25, 0.6), r.uniform(0.25, 0.6)
        px, py = r.uniform(0, 6.3), r.uniform(0, 6.3)
        out = []
        for i, (x, y) in enumerate(dense):
            out.append((x + amp * math.sin(i * fx + px) + r.uniform(-.3, .3) * amp,
                        y + amp * math.sin(i * fy + py) + r.uniform(-.3, .3) * amp))
        return out

    def line(self, pts, w=6, col=INK, amp=2.2, closed=False):
        z = self.cam[2]
        pts = [self.tp(p) for p in self._wobble(list(pts), amp, closed)]
        if closed:
            pts = pts + [pts[0]]
        W = max(1, int(w * self.ss * z))
        self.d.line(pts, fill=col, width=W, joint="curve")
        r = W / 2
        for p in (pts[0], pts[-1]):
            self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    def poly(self, pts, fill, w=6, col=INK, amp=2.2, outline=True):
        pts = list(pts)
        wob = self._wobble(pts, amp * 0.6, True)
        self.d.polygon([self.tp(p) for p in wob], fill=fill)
        if outline and w > 0:
            self.line(pts, w, col, amp, closed=True)

    def text(self, xy, s, size, col=INK, anchor="mm", stroke=0, stroke_col=WHITE, arabic=True):
        z = self.cam[2]
        px = max(8, int(size * self.ss * z))
        f = font(px, latin=not arabic)
        bang = ""
        if arabic and s.endswith("!"):
            bang = "!" * (len(s) - len(s.rstrip("!")))
            s = s.rstrip("!")
        txt = ar(s) if arabic else s
        x, y = self.tp(xy)
        if bang:
            fl = font(px, latin=True)
            bw = fl.getlength(bang)
            tw = f.getlength(txt)
            self.d.text((x + bw / 2, y), txt, font=f, fill=col, anchor=anchor)
            self.d.text((x + bw / 2 - tw / 2 - bw / 2 - 4, y), bang, font=fl, fill=col, anchor="mm")
            return
        self.d.text((x, y), txt, font=f, fill=col, anchor=anchor,
                    stroke_width=int(stroke * self.ss * z), stroke_fill=stroke_col)


def ell(cx, cy, rx, ry, n=36, a0=0, a1=360):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]


def capsule(p1, p2, r, n=8):
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    pts = []
    for i in range(n + 1):
        a = ang - math.pi / 2 + math.pi * i / n
        pts.append((p2[0] + r * math.cos(a), p2[1] + r * math.sin(a)))
    for i in range(n + 1):
        a = ang + math.pi / 2 + math.pi * i / n
        pts.append((p1[0] + r * math.cos(a), p1[1] + r * math.sin(a)))
    return pts


class Xf:
    def __init__(self, x, y, s, flip=1):
        self.x, self.y, self.s, self.f = x, y, s, flip

    def __call__(self, px, py):
        return (self.x + px * self.s * self.f, self.y + py * self.s)

    def pts(self, lst):
        return [self(*p) for p in lst]


# ---------------------------------------------------------------- faces
def eye(pen, P, s, ex, ey, kind, look=(0, 0), w=5):
    if kind == "dot":
        pen.poly(P.pts(ell(ex, ey, 15, 19, 16)), WHITE, w * s)
        pen.poly(P.pts(ell(ex + look[0] * 5, ey + 3 + look[1] * 4, 7, 8, 10)), INK, 0)
    elif kind == "wide":
        pen.poly(P.pts(ell(ex, ey, 25, 28, 20)), WHITE, w * s)
        pen.poly(P.pts(ell(ex, ey, 4, 4, 8)), INK, 0)
    elif kind == "happy":
        pen.line(P.pts(ell(ex, ey + 8, 16, 14, 10, 200, 340)), 6 * s)
    elif kind == "squint":
        pen.line(P.pts([(ex - 17, ey + 2), (ex + 17, ey - 2)]), 6 * s)
    elif kind == "evil":
        pen.poly(P.pts([(ex - 20, ey - 6), (ex + 20, ey + 4), (ex + 14, ey + 12), (ex - 16, ey + 8)]), (255, 230, 120), w * s)
        pen.poly(P.pts(ell(ex + 3, ey + 6, 5, 5, 8)), INK, 0)
    elif kind == "closed":
        pen.line(P.pts(ell(ex, ey, 16, 10, 10, 20, 160)), 6 * s)


def brow(pen, P, s, x0, y0, x1, y1, w=7):
    pen.line(P.pts([(x0, y0), ((x0 + x1) / 2, min(y0, y1) - 4), (x1, y1)]), w * s)


def mouth(pen, P, s, cx, cy, kind, m):
    """m = 0..1 openness"""
    if kind == "grin":
        h = 30 + 35 * m
        pts = [(cx - 62, cy - 12)] + ell(cx, cy - 12, 62, h, 16, 0, 180)
        pen.poly(P.pts(pts), DARKRED, 6 * s)
        pen.poly(P.pts([(cx - 52, cy - 10), (cx + 52, cy - 10), (cx + 44, cy + 4), (cx - 44, cy + 4)]), WHITE, 0)
        pen.line(P.pts([(cx - 62, cy - 12), (cx + 62, cy - 12)]), 6 * s)
    elif kind == "talk":
        h = 5 + 30 * m
        if h < 8:
            pen.line(P.pts(ell(cx, cy - 6, 32, 10, 10, 20, 160)), 6 * s)
        else:
            pen.poly(P.pts(ell(cx, cy, 30 + 6 * m, h, 18)), DARKRED, 6 * s)
            if h > 16:
                pen.poly(P.pts(ell(cx, cy + h * 0.55, 16, h * 0.3, 10)), (230, 110, 110), 0)
    elif kind == "O":
        h = 26 + 30 * m
        pen.poly(P.pts(ell(cx, cy + 10, 22 + 6 * m, h, 18)), DARKRED, 6 * s)
    elif kind == "evil":
        h = 18 + 30 * m
        top = [(cx - 70, cy - 22), (cx + 70, cy - 30)]
        pts = [top[0]] + [(cx - 70 + 140 * i / 10, cy - 22 - 8 * i / 10 + h * math.sin(math.pi * i / 10)) for i in range(11)] + [top[1]]
        pen.poly(P.pts(pts), DARKRED, 6 * s)
        # zigzag teeth
        teeth = []
        for i in range(9):
            x = cx - 64 + 128 * i / 8
            teeth.append((x, cy - 24 - 7 * i / 8 + (12 if i % 2 else 0)))
        pen.line(P.pts(teeth), 4 * s)
    elif kind == "flat":
        if m > 0.15:
            pen.poly(P.pts(ell(cx + 12, cy, 16 + 4 * m, 5 + 18 * m, 12)), DARKRED, 5 * s)
        else:
            pen.line(P.pts([(cx - 22, cy + 4), (cx - 5, cy - 2), (cx + 10, cy + 3), (cx + 30, cy - 4)]), 6 * s)
    elif kind == "sad":
        if m > 0.15:
            pen.poly(P.pts(ell(cx, cy + 4, 26, 6 + 20 * m, 14)), DARKRED, 6 * s)
        else:
            pen.line(P.pts(ell(cx, cy + 22, 32, 18, 10, 200, 340)), 6 * s)


# ---------------------------------------------------------------- Saad
SAAD_POSES = {
    "idle": [(110, -205), (125, -140)],
    "talk": [(120, -230), (170, -285)],
    "selfie": [(135, -330), (150, -430)],
    "phone": [(130, -300), (105, -405)],
    "shock": [(140, -335), (175, -440)],
    "give": [(120, -230), (185, -235)],
    "hug": [(150, -270), (230, -320)],
    "facepalm": [(120, -300), (30, -420)],
}


def arm(pen, P, s, sh, el, ha, sleeve, hand_col=WHITE, w=5):
    pen.poly(P.pts(capsule(sh, el, 24)), sleeve, w * s)
    pen.poly(P.pts(capsule(el, ha, 21)), sleeve, w * s)
    pen.poly(P.pts(ell(ha[0], ha[1], 22, 22, 12)), hand_col, w * s)


def mirror(pose):
    return [(-x, y) for x, y in pose]


SKIN = (236, 198, 160)
SAAD_LOOK = "curly"  # or "classy"
BLACK_SHIRT = (38, 38, 42)
LIME = (150, 205, 60)
SHIRT_Y = (245, 225, 70)


def curly_cloud(cx, cy, R, a0, a1, n, bump):
    pts = []
    for i in range(n):
        aa = math.radians(a0 + (a1 - a0) * i / n)
        ab = math.radians(a0 + (a1 - a0) * (i + 1) / n)
        for j in range(5):
            k = j / 4
            a = aa + (ab - aa) * k
            rr = R + bump * math.sin(math.pi * k)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def draw_saad(pen, x, y, s, expr="talk", m=0.0, pose="idle", lpose=None, flip=1, t=0.0, prop=None):
    P = Xf(x, y, s, flip)
    # legs + shoes
    pen.poly(P.pts([(-48, -150), (-6, -150), (-10, -8), (-46, -8)]), PANTS, 5 * s)
    pen.poly(P.pts([(6, -150), (48, -150), (46, -8), (10, -8)]), PANTS, 5 * s)
    pen.poly(P.pts(ell(-36, -4, 36, 14, 12)), INK, 0)
    pen.poly(P.pts(ell(36, -4, 36, 14, 12)), INK, 0)
    bob = (16 * m + 4 * math.sin(t * 3.1)) * s
    P = Xf(x, y - bob, s, flip)
    hc = (0, -432)
    # left arm behind body
    lp = SAAD_POSES[lpose] if lpose else SAAD_POSES[pose if pose in ("shock",) else "idle"]
    lp = mirror(lp)
    classy = SAAD_LOOK == "classy"
    SLEEVE = BLACK_SHIRT if classy else LIME
    arm(pen, P, s, (-80, -280), lp[0], lp[1], SLEEVE, SKIN)
    if classy:
        pen.poly(P.pts([(-90, -305), (90, -305), (100, -125), (-100, -125)]), BLACK_SHIRT, 6 * s)
        pen.line(P.pts([(0, -295), (0, -130)]), 3 * s, (80, 80, 88), amp=1)
        for by in (-250, -210, -170):
            pen.poly(P.pts(ell(6, by, 4, 4, 6)), (110, 110, 118), 0, amp=0)
        pen.poly(P.pts([(-26, -330), (26, -330), (24, -298), (-24, -298)]), SKIN, 4 * s)
        pen.poly(P.pts([(-40, -312), (-4, -300), (-14, -282), (-46, -296)]), BLACK_SHIRT, 3 * s, (110, 110, 118))
        pen.poly(P.pts([(40, -312), (4, -300), (14, -282), (46, -296)]), BLACK_SHIRT, 3 * s, (110, 110, 118))
        # bow tie
        pen.poly(P.pts([(-38, -312), (0, -298), (-38, -284)]), (20, 20, 22), 3 * s, (120, 120, 128))
        pen.poly(P.pts([(38, -312), (0, -298), (38, -284)]), (20, 20, 22), 3 * s, (120, 120, 128))
        pen.poly(P.pts(ell(0, -298, 8, 8, 8)), (20, 20, 22), 3 * s, (120, 120, 128))
        # long bead necklace with pendant
        for i in range(17):
            k = i / 16
            bx = -46 + 92 * k
            byy = -300 + 150 * math.sin(math.pi * k)
            pen.poly(P.pts(ell(bx, byy, 3.5, 3.5, 6)), (190, 190, 195), 0, amp=0)
        pen.poly(P.pts(ell(0, -138, 7, 11, 8)), (200, 200, 205), 2 * s)
    else:
        # torso: lime jacket open over yellow shirt
        pen.poly(P.pts([(-90, -305), (90, -305), (102, -125), (-102, -125)]), LIME, 6 * s)
        pen.poly(P.pts([(-32, -300), (32, -300), (24, -128), (-24, -128)]), SHIRT_Y, 4 * s)
        pen.line(P.pts([(-32, -300), (-48, -240), (-30, -200)]), 4 * s)
        pen.line(P.pts([(32, -300), (48, -240), (30, -200)]), 4 * s)
        pen.poly(P.pts([(-26, -330), (26, -330), (24, -298), (-24, -298)]), SKIN, 4 * s)
        pen.poly(P.pts([(-58, -312), (-22, -300), (-30, -276), (-66, -294)]), WHITE, 4 * s)
        pen.poly(P.pts([(58, -312), (22, -300), (30, -276), (66, -294)]), WHITE, 4 * s)
    # ears
    pen.poly(P.pts(ell(-110, -425, 18, 26, 12)), SKIN, 5 * s)
    pen.poly(P.pts(ell(110, -425, 18, 26, 12)), SKIN, 5 * s)
    if not classy:
        pen.poly(P.pts(curly_cloud(hc[0], hc[1] - 25, 125, 170, 370, 11, 22)), INK, 4 * s)
    # head: slightly long oval
    pen.poly(P.pts(ell(hc[0], hc[1], 108, 130, 32)), SKIN, 6 * s)
    # light stubble on jaw
    r = random.Random(11)
    for _ in range(0 if classy else 14):
        a = r.uniform(35, 145); rr = r.uniform(88, 104)
        pen.poly(P.pts(ell(rr * math.cos(math.radians(a)), -432 + rr * math.sin(math.radians(a)) * 1.15, 2.0, 2.0, 6)), (120, 95, 80), 0, amp=0)
    ey = -448
    # arched worried-happy brows (inner ends lifted) - his signature look
    def brows(lift=0):
        brow(pen, P, s, -74, -478 - lift, -20, -500 - lift, 13)
        brow(pen, P, s, 20, -500 - lift, 74, -478 - lift, 13)
    if expr == "talk":
        eye(pen, P, s, -40, ey, "dot"); eye(pen, P, s, 40, ey, "dot")
        pen.line(P.pts(ell(-40, ey + 14, 16, 6, 8, 20, 160)), 3 * s)  # cheek squint
        pen.line(P.pts(ell(40, ey + 14, 16, 6, 8, 20, 160)), 3 * s)
        brows()
        mouth(pen, P, s, 0, -366, "grin", 0.15 + 0.85 * m)
    elif expr == "grin":
        eye(pen, P, s, -40, ey, "happy"); eye(pen, P, s, 40, ey, "happy")
        brows(4)
        mouth(pen, P, s, 0, -368, "grin", max(0.4, m))
    elif expr == "shock":
        eye(pen, P, s, -42, ey, "wide"); eye(pen, P, s, 42, ey, "wide")
        brows(18)
        mouth(pen, P, s, 0, -372, "O", m)
    elif expr == "sad":
        eye(pen, P, s, -40, ey, "dot", (0, 1)); eye(pen, P, s, 40, ey, "dot", (0, 1))
        brows(6)
        mouth(pen, P, s, 0, -366, "sad", m)
        pen.poly(P.pts(ell(-50, -415 + (t * 60) % 40, 7, 11, 8)), (120, 190, 240), 3 * s)
    elif expr == "smug":
        eye(pen, P, s, -40, ey, "closed"); eye(pen, P, s, 40, ey, "dot", (1, 0))
        brow(pen, P, s, -74, -484, -20, -490, 13); brow(pen, P, s, 20, -506, 74, -490, 13)
        mouth(pen, P, s, 0, -366, "grin", max(0.2, m))
    # big nose
    pen.poly(P.pts([(-6, -452), (-22, -410), (-30, -398), (-14, -388), (0, -394), (14, -388), (30, -398), (20, -412), (6, -452)]), (226, 180, 140), 5 * s, amp=1.2)
    pen.poly(P.pts(ell(-12, -396, 5, 3, 6)), INK, 0, amp=0)
    pen.poly(P.pts(ell(12, -396, 5, 3, 6)), INK, 0, amp=0)
    if classy:
        # slicked-back pompadour: smooth volume, neat hairline, glossy streaks
        hair = ell(hc[0], hc[1] - 20, 116, 128, 18, 188, 352) + [(112, -470), (98, -505), (60, -522), (20, -528), (-20, -526), (-60, -520), (-98, -505), (-112, -470)]
        quiff = [(-70, -545), (-20, -600), (40, -606), (95, -575), (112, -530), (60, -555), (0, -560), (-50, -540)]
        pen.poly(P.pts(hair), (28, 26, 26), 4 * s)
        pen.poly(P.pts(quiff), (28, 26, 26), 4 * s)
        for k in (-50, 0, 50):
            pen.line(P.pts([(k - 25, -528), (k + 5, -575), (k + 40, -592)]), 4 * s, (120, 120, 125), amp=0.8)
    else:
        top = curly_cloud(hc[0], hc[1] - 30, 122, 192, 348, 8, 20)
        hair = top + [(112, -470), (92, -505), (70, -492), (50, -515), (25, -500), (0, -520), (-25, -502), (-50, -518), (-72, -494), (-94, -508), (-112, -470)]
        pen.poly(P.pts(hair), INK, 4 * s)
        for (cx, cy) in [(-60, -560), (-5, -580), (55, -562), (-85, -520), (85, -525)]:
            pen.line(P.pts(ell(cx, cy, 13, 10, 8, 200, 470)), 3 * s, (110, 110, 110), amp=0.8)
    # sideburns
    pen.poly(P.pts([(-110, -470), (-96, -470), (-98, -420), (-108, -415)]), INK, 0)
    pen.poly(P.pts([(110, -470), (96, -470), (98, -420), (108, -415)]), INK, 0)
    # right arm front
    rp = SAAD_POSES[pose]
    if pose == "talk":
        wv = math.sin(t * 9) * 26 + m * 20
        rp = [(rp[0][0], rp[0][1] + wv * .3), (rp[1][0] + wv * .5, rp[1][1] + wv)]
    arm(pen, P, s, (80, -280), rp[0], rp[1], SLEEVE, SKIN)
    if pose in ("phone", "selfie"):
        draw_phone(pen, P(rp[1][0] - 6, rp[1][1] - 20), s, ang=0)
    if prop == "money":
        draw_money_stack(pen, P(rp[1][0] + 20, rp[1][1] - 10), s * 0.8)
    return P(0, -430)


# ---------------------------------------------------------------- Thief
THIEF_POSES = {
    "idle": [(105, -260), (115, -180)],
    "wave": [(140, -380), (165, -480)],
    "selfie": [(150, -400), (170, -520)],
    "beckon": [(150, -290), (215, -330)],
    "phone": [(130, -360), (100, -480)],
    "take": [(130, -280), (190, -300)],
    "hug": [(-60, -260), (-170, -235)],
    "point": [(150, -320), (240, -330)],
}


def draw_thief(pen, x, y, s, mode="nice", m=0.0, pose="idle", flip=1, t=0.0, look=(0, 0)):
    P = Xf(x, y, s, flip)
    pen.poly(P.pts([(-50, -165), (-8, -165), (-12, -8), (-48, -8)]), (60, 60, 70), 5 * s)
    pen.poly(P.pts([(8, -165), (50, -165), (48, -8), (12, -8)]), (60, 60, 70), 5 * s)
    pen.poly(P.pts(ell(-36, -4, 34, 13, 12)), (120, 70, 40), 4 * s)
    pen.poly(P.pts(ell(36, -4, 34, 13, 12)), (120, 70, 40), 4 * s)
    bob = (16 * m + 4 * math.sin(t * 2.7 + 1)) * s
    P = Xf(x, y - bob, s, flip)
    shirt = (235, 235, 235)
    arm(pen, P, s, (-78, -345), (-105, -260), (-115, -180), shirt)
    torso = [(-82, -365), (82, -365), (90, -140), (-90, -140)]
    pen.poly(P.pts(torso), shirt, 0)
    for i in range(5):  # stripes
        yy = -340 + i * 42
        pen.poly(P.pts([(-86, yy), (86, yy), (87, yy + 18), (-87, yy + 18)]), INK, 0, amp=1)
    pen.line(P.pts(torso), 6 * s, closed=True)
    # neck + head
    hc = (0, -480)
    pen.poly(P.pts(ell(hc[0], hc[1], 105, 118, 32)), WHITE, 6 * s)
    ey = -490
    if mode == "nice":
        eye(pen, P, s, -38, ey, "dot", look); eye(pen, P, s, 38, ey, "dot", look)
        brow(pen, P, s, -60, -532, -20, -538); brow(pen, P, s, 20, -538, 60, -532)
        mouth(pen, P, s, 0, -425, "grin", m)
    else:
        # shadow over eyes
        pen.poly(P.pts([(-95, -520), (95, -520), (90, -465), (-90, -465)]), (200, 200, 205), 0, amp=1)
        eye(pen, P, s, -38, ey, "evil"); eye(pen, P, s, 38, ey, "evil")
        pen.line(P.pts([(-72, -530), (-12, -505)]), 10 * s)
        pen.line(P.pts([(72, -530), (12, -505)]), 10 * s)
        mouth(pen, P, s, 0, -420, "evil", m)
        # stubble
        r = random.Random(7)
        for _ in range(26):
            a = r.uniform(30, 150)
            rr = r.uniform(70, 98)
            px, py = rr * math.cos(math.radians(a)), -480 + rr * math.sin(math.radians(a)) * 1.08
            pen.poly(P.pts(ell(px, py, 2.5, 2.5, 6)), INK, 0, amp=0)
    # cap
    cap_col = RED
    pen.poly(P.pts(ell(0, -540, 108, 70, 20, 180, 360) + [(108, -540)]), cap_col, 6 * s)
    pen.poly(P.pts([(20, -548), (175, -548), (170, -528), (20, -530)]), cap_col, 6 * s)
    # right arm
    rp = THIEF_POSES[pose]
    if pose == "beckon":
        k = math.sin(t * 12) * 18
        rp = [rp[0], (rp[1][0] - k, rp[1][1] - abs(k))]
    if pose == "wave":
        k = math.sin(t * 13) * 30
        rp = [rp[0], (rp[1][0] + k, rp[1][1])]
    arm(pen, P, s, (78, -345), rp[0], rp[1], shirt)
    if pose in ("phone", "selfie"):
        draw_phone(pen, P(rp[1][0] - 6, rp[1][1] - 22), s)
    return P(0, -480)


# ---------------------------------------------------------------- Listener (bust)
def draw_listener(pen, x, y, s, m=0.0, t=0.0, qmarks=True, mood="puzzled"):
    P = Xf(x, y - (14 * m + 4 * math.sin(t * 2.9)) * s, s)
    # shoulders
    pen.poly(P.pts([(-190, 260), (-150, 140), (150, 140), (190, 260)]), BLUE, 6 * s)
    pen.line(P.pts([(-30, 140), (0, 185), (30, 140)]), 5 * s)
    # head
    pen.poly(P.pts(ell(0, 0, 135, 150, 32)), WHITE, 6 * s)
    # hair flat top
    pen.poly(P.pts(ell(0, -40, 138, 112, 16, 190, 350) + [(118, -70), (60, -95), (0, -88), (-60, -98), (-118, -72)]), (60, 45, 35), 5 * s)
    tilt = math.sin(t * 2.3) * 6 + 10 * m
    if mood == "laugh":
        eye(pen, P, s, -55, -30, "happy"); eye(pen, P, s, 55, -30, "happy")
        brow(pen, P, s, -85, -80 - tilt, -25, -88 - tilt, 8); brow(pen, P, s, 25, -88 - tilt, 85, -80 - tilt, 8)
        pen.line(P.pts([(5, -10), (-8, 30), (10, 34)]), 5 * s)
        mouth(pen, P, s, 0, 90, "grin", max(0.3, m))
        for i in range(2):  # laugh tears
            pen.poly(P.pts(ell(-95 + 190 * i, -10 + (t * 80) % 30, 7, 11, 8)), (120, 190, 240), 3 * s)
    else:
        # puzzled: left brow high, right brow low
        brow(pen, P, s, -85, -70 - tilt, -25, -95 - tilt, 8)
        pen.line(P.pts([(25, -45), (85, -38)]), 8 * s)
        eye(pen, P, s, -55, -35, "wide")
        eye(pen, P, s, 55, -18, "squint")
        pen.line(P.pts([(5, -10), (-8, 30), (10, 34)]), 5 * s)
        mouth(pen, P, s, 0, 80, "flat", m)
    if qmarks and mood != "laugh":
        for i, (qx, qy) in enumerate([(150, -180), (215, -120), (110, -250)]):
            bob = math.sin(t * 7 + i) * 12
            pen.text(P(qx, qy + bob), "?", int(90 * s) - i * 15, INK, arabic=False)


# ---------------------------------------------------------------- props
def draw_phone(pen, c, s, ang=0):
    x, y = c
    pen.poly([(x - 22 * s, y - 40 * s), (x + 22 * s, y - 40 * s), (x + 22 * s, y + 40 * s), (x - 22 * s, y + 40 * s)], INK, 4 * s, amp=1)
    pen.poly([(x - 15 * s, y - 31 * s), (x + 15 * s, y - 31 * s), (x + 15 * s, y + 28 * s), (x - 15 * s, y + 28 * s)], (90, 140, 200), 0, amp=0.5)


def draw_money_stack(pen, c, s, n=4):
    x, y = c
    for i in range(n):
        yy = y - i * 14 * s
        pen.poly([(x - 75 * s, yy - 20 * s), (x + 75 * s, yy - 20 * s), (x + 75 * s, yy + 14 * s), (x - 75 * s, yy + 14 * s)], GREEN, 4 * s, amp=1)
    yy = y - (n - 1) * 14 * s
    pen.poly([(x - 14 * s, yy - 22 * s), (x + 14 * s, yy - 22 * s), (x + 14 * s, yy + 16 * s), (x - 14 * s, yy + 16 * s)], (240, 230, 200), 3 * s, amp=0.5)


def draw_bill(pen, x, y, s, ang):
    pts = [(-60, -28), (60, -28), (60, 28), (-60, 28)]
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    pen.poly(pts, GREEN, 4 * s, amp=1)
    pen.text((x, y), "100", int(26 * s), (30, 80, 30), arabic=False)


def draw_hummer(pen, x, y, s, flip=1, col=HUMMER, wash=0.0, t=0.0):
    P = Xf(x, y, s, flip)
    body = [(-300, -70), (-300, -200), (-180, -210), (-150, -320), (170, -320), (200, -210), (300, -200), (300, -70)]
    pen.poly(P.pts(body), col, 6 * s)
    pen.poly(P.pts([(-135, -300), (5, -300), (5, -215), (-160, -215)]), GLASS, 5 * s)
    pen.poly(P.pts([(25, -300), (155, -300), (180, -215), (25, -215)]), GLASS, 5 * s)
    pen.line(P.pts([(-300, -150), (300, -150)]), 4 * s, (90, 90, 95))
    for gx in range(255, 300, 12):
        pen.line(P.pts([(gx, -195), (gx, -160)]), 3 * s, (150, 150, 150), amp=0.5)
    pen.poly(P.pts(ell(290, -185, 10, 10, 8)), (255, 240, 170), 3 * s)
    for wx in (-190, 190):
        pen.poly(P.pts(ell(wx, -70, 78, 78, 20)), INK, 0)
        pen.poly(P.pts(ell(wx, -70, 36, 36, 14)), (150, 150, 155), 5 * s)
    if wash > 0:
        r = random.Random(3)
        for i in range(int(22 * wash)):
            bx, by = r.uniform(-300, 300), r.uniform(-330, -60)
            rr = r.uniform(14, 34) * (1 + 0.15 * math.sin(t * 6 + i))
            pen.poly(P.pts(ell(bx, by, rr, rr, 12)), (235, 245, 255), 3 * s, (120, 170, 210))


def bubble(pen, x, y, text, size=62, tail=None, col=WHITE, shout=False):
    size = max(10, size)
    f = font(int(size))
    w = f.getlength(ar(text)) + 70
    h = size * 1.6
    if shout:
        pts = []
        for i in range(24):
            a = 2 * math.pi * i / 24
            rr = 1.0 if i % 2 == 0 else 0.78
            pts.append((x + (w / 2 + 30) * rr * math.cos(a), y + (h / 2 + 30) * rr * math.sin(a)))
        pen.poly(pts, col, 6)
    else:
        if tail:
            pen.poly([(x - 20, y + h / 2 - 8), (x + 20, y + h / 2 - 8), tail], col, 6)
        pen.poly(ell(x, y, w / 2, h / 2, 28), col, 6)
        if tail:
            pen.poly([(x - 16, y + h / 2 - 12), (x + 16, y + h / 2 - 12), (x, y + h / 2 + 4)], col, 0, amp=0)
    pen.text((x, y + 4), text, size)


def flash_lines(pen, cx, cy, r0, r1, n=14, col=(250, 210, 60), w=8):
    for i in range(n):
        a = 2 * math.pi * i / n
        pen.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], w, col, amp=1)


# ================================================================ generic character builder
# draw_person(pen, x, y, s, LOOK, expr, m, pose, ...) draws ANY new character from a look dict,
# so a new story needs no new drawing code. (x, y) = point between the feet; full height ~620*s.
PERSON_POSES = dict(SAAD_POSES, **{k: v for k, v in THIEF_POSES.items() if k not in SAAD_POSES})
PERSON_POSES.update({"wave": [(140, -330), (165, -440)], "beckon": [(150, -250), (215, -290)],
                     "point": [(150, -280), (250, -290)], "take": [(130, -240), (190, -260)],
                     "fist": [(150, -320), (160, -440)], "hips": [(140, -220), (90, -160)]})

SKIN_TONES = {"light": (243, 214, 184), "medium": SKIN, "tan": (205, 160, 120), "brown": (160, 110, 75), "white": WHITE}

DEFAULT_LOOK = dict(
    skin=SKIN,              # RGB or key of SKIN_TONES ("white" = classic meme-face)
    hair="short",           # short | curly | slick | long | bald | spiky | afro | receding | hijab | none
    hair_col=(40, 30, 25),
    shirt_col=BLUE, stripes=None,   # stripes: RGB of stripe colour or None
    jacket_col=None,        # open jacket over the shirt
    tie_col=None, bowtie=False, necklace=False,
    pants_col=PANTS, shoes_col=INK,
    dress_col=None,         # long dress / galabeya instead of shirt+pants
    beard=None,             # None | stubble | full | goatee
    mustache=False, glasses=False, sunglasses=False,
    cap_col=None,           # baseball cap
    nose="normal",          # normal | big | small
    lashes=False,           # feminine eyes
    wide=1.0,               # body width factor (1.25 = chubby)
    talk_mouth="talk",      # mouth used while talking: talk | grin
    brow_style="normal",    # normal | worried | thick
    face="oval",            # oval | round | long | square | pear  (caricature: pick the most obvious one)
    ears="normal",          # normal | big | none
    blush=False,            # pink cheeks
)


def _look(look):
    L = dict(DEFAULT_LOOK)
    L.update(look or {})
    if isinstance(L["skin"], str):
        L["skin"] = SKIN_TONES[L["skin"]]
    return L


def _brows(pen, P, s, kind, lift=0, w=10):
    if kind == "angry":
        pen.line(P.pts([(-74, -492 - lift), (-16, -468 - lift)]), w * s)
        pen.line(P.pts([(74, -492 - lift), (16, -468 - lift)]), w * s)
    elif kind == "worried":
        brow(pen, P, s, -74, -478 - lift, -20, -500 - lift, w)
        brow(pen, P, s, 20, -500 - lift, 74, -478 - lift, w)
    elif kind == "puzzled":
        brow(pen, P, s, -74, -490 - lift, -20, -512 - lift, w)
        pen.line(P.pts([(20, -470), (74, -464)]), w * s)
    else:
        brow(pen, P, s, -72, -486 - lift, -22, -492 - lift, w)
        brow(pen, P, s, 22, -492 - lift, 72, -486 - lift, w)


def face_outline(shape, small=False):
    """head outline points around centre (0,-432)."""
    if small:
        return ell(0, -432, 96, 116, 32)
    if shape == "round":
        return ell(0, -430, 122, 120, 32)
    if shape == "long":
        return ell(0, -440, 98, 148, 32)
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        c, sn = math.cos(a), math.sin(a)
        if shape == "square":   # superellipse
            x = 112 * math.copysign(abs(c) ** 0.6, c); y = 128 * math.copysign(abs(sn) ** 0.6, sn)
        elif shape == "pear":   # wide jaw
            x = (100 + 26 * max(0, sn)) * c; y = 130 * sn
        else:
            x, y = 108 * c, 130 * sn
        pts.append((x, -432 + y))
    return pts


def draw_person(pen, x, y, s, look=None, expr="talk", m=0.0, pose="idle", lpose=None, flip=1, t=0.0, prop=None):
    """expr: talk grin shock sad smug angry evil puzzled laugh scared.  pose: see PERSON_POSES.
    prop: phone | money | None.  Returns head-centre point (for bubble tails)."""
    L = _look(look)
    P = Xf(x, y, s, flip)
    wd = L["wide"]
    sk = L["skin"]
    # legs / dress
    if L["dress_col"]:
        pen.poly(P.pts([(-30, -40), (-8, -40), (-10, -8), (-30, -8)]), sk, 4 * s)
        pen.poly(P.pts([(8, -40), (30, -40), (30, -8), (10, -8)]), sk, 4 * s)
    else:
        pen.poly(P.pts([(-48 * wd, -150), (-6, -150), (-10, -8), (-46 * wd, -8)]), L["pants_col"], 5 * s)
        pen.poly(P.pts([(6, -150), (48 * wd, -150), (46 * wd, -8), (10, -8)]), L["pants_col"], 5 * s)
    pen.poly(P.pts(ell(-36 * wd, -4, 36, 14, 12)), L["shoes_col"], 0 if L["shoes_col"] == INK else 4 * s)
    pen.poly(P.pts(ell(36 * wd, -4, 36, 14, 12)), L["shoes_col"], 0 if L["shoes_col"] == INK else 4 * s)
    bob = (16 * m + 4 * math.sin(t * 3.1 + x * 0.01)) * s
    P = Xf(x, y - bob, s, flip)
    hc = (0, -432)
    body_col = L["dress_col"] or L["shirt_col"]
    sleeve = L["jacket_col"] or body_col
    # long hair / hijab drape behind everything
    if L["hair"] == "long":
        pen.poly(P.pts(ell(0, -420, 128, 150, 24, 180, 360) + [(128, -300), (90, -285), (-90, -285), (-128, -300)]), L["hair_col"], 4 * s)
    if L["hair"] == "hijab":
        pen.poly(P.pts(ell(0, -425, 132, 150, 28, 180, 360) + [(140, -330), (120, -250), (-120, -250), (-140, -330)]), L["hair_col"], 5 * s)
    # back arm
    lp = PERSON_POSES[lpose] if lpose else PERSON_POSES["shock" if pose == "shock" else "idle"]
    arm(pen, P, s, (-80 * wd, -280), (-lp[0][0] - 80 * (wd - 1), lp[0][1]), (-lp[1][0] - 80 * (wd - 1), lp[1][1]), sleeve, sk)
    # torso
    if L["dress_col"]:
        pen.poly(P.pts([(-88 * wd, -305), (88 * wd, -305), (130 * wd, -40), (-130 * wd, -40)]), L["dress_col"], 6 * s)
    else:
        torso = [(-90 * wd, -305), (90 * wd, -305), (102 * wd, -125), (-102 * wd, -125)]
        pen.poly(P.pts(torso), body_col, 0 if L["stripes"] else 6 * s)
        if L["stripes"]:
            for i in range(4):
                yy = -285 + i * 42
                pen.poly(P.pts([(-94 * wd, yy), (94 * wd, yy), (96 * wd, yy + 18), (-96 * wd, yy + 18)]), L["stripes"], 0, amp=1)
            pen.line(P.pts(torso), 6 * s, closed=True)
        if L["jacket_col"]:
            pen.poly(P.pts([(-90 * wd, -305), (-30, -300), (-22, -128), (-102 * wd, -125)]), L["jacket_col"], 5 * s)
            pen.poly(P.pts([(90 * wd, -305), (30, -300), (22, -128), (102 * wd, -125)]), L["jacket_col"], 5 * s)
    # neck + collar
    pen.poly(P.pts([(-26, -330), (26, -330), (24, -298), (-24, -298)]), sk, 4 * s)
    if L["tie_col"]:
        pen.poly(P.pts([(-12, -300), (12, -300), (16, -180), (0, -160), (-16, -180)]), L["tie_col"], 4 * s)
    if L["bowtie"]:
        bt = L["bowtie"] if isinstance(L["bowtie"], tuple) else (20, 20, 22)
        pen.poly(P.pts([(-38, -312), (0, -298), (-38, -284)]), bt, 3 * s)
        pen.poly(P.pts([(38, -312), (0, -298), (38, -284)]), bt, 3 * s)
        pen.poly(P.pts(ell(0, -298, 8, 8, 8)), bt, 3 * s)
    if L["necklace"]:
        nc = L["necklace"] if isinstance(L["necklace"], tuple) else (200, 200, 205)
        for i in range(15):
            k = i / 14
            pen.poly(P.pts(ell(-44 + 88 * k, -300 + 130 * math.sin(math.pi * k), 3.5, 3.5, 6)), nc, 0, amp=0)
    if L["hair"] == "afro":
        pen.poly(P.pts(curly_cloud(0, -470, 150, 0, 360, 14, 26)), L["hair_col"], 4 * s)
    # ears
    fw = {"round": 122, "long": 98, "square": 112, "pear": 104}.get(L["face"], 108)
    if L["hair"] not in ("hijab", "long") and L["ears"] != "none":
        er = (26, 38) if L["ears"] == "big" else (18, 26)
        pen.poly(P.pts(ell(-fw - 2, -425, *er, 12)), sk, 5 * s)
        pen.poly(P.pts(ell(fw + 2, -425, *er, 12)), sk, 5 * s)
    # head
    pen.poly(P.pts(face_outline(L["face"], L["hair"] == "hijab")), sk, 6 * s)
    if L["blush"]:
        pen.poly(P.pts(ell(-64, -405, 16, 9, 10)), PINK, 0, amp=0)
        pen.poly(P.pts(ell(64, -405, 16, 9, 10)), PINK, 0, amp=0)
    # beard
    if L["beard"] == "goatee":
        pen.poly(P.pts([(-34, -352), (34, -352), (26, -318), (0, -302), (-26, -318)]), L["hair_col"], 4 * s)
    if L["beard"] == "full":
        pen.poly(P.pts(ell(0, -420, 106, 118, 20, 10, 170) + [(-60, -390), (0, -380), (60, -390)]), L["hair_col"], 4 * s)
    elif L["beard"] == "stubble" or (expr == "evil" and not L["lashes"]):
        r = random.Random(7)
        for _ in range(26):
            a = r.uniform(30, 150); rr = r.uniform(80, 102)
            pen.poly(P.pts(ell(rr * math.cos(math.radians(a)), -432 + rr * math.sin(math.radians(a)) * 1.15, 2.4, 2.4, 6)), INK, 0, amp=0)
    # face
    ey = -448
    bs = "worried" if L["brow_style"] == "worried" else "normal"
    bw = 13 if L["brow_style"] in ("thick", "worried") else 9
    if expr == "evil":
        pen.poly(P.pts([(-95, -480), (95, -480), (90, -425), (-90, -425)]), (200, 200, 205), 0, amp=1)
    if expr in ("talk", "smug"):
        el, er = ("closed", "dot") if expr == "smug" else ("dot", "dot")
        eye(pen, P, s, -40, ey, el); eye(pen, P, s, 40, ey, er, (1, 0) if expr == "smug" else (0, 0))
        _brows(pen, P, s, bs, 0, bw)
    elif expr in ("grin", "laugh"):
        eye(pen, P, s, -40, ey, "happy"); eye(pen, P, s, 40, ey, "happy")
        _brows(pen, P, s, bs, 6, bw)
    elif expr in ("shock", "scared"):
        eye(pen, P, s, -42, ey, "wide"); eye(pen, P, s, 42, ey, "wide")
        _brows(pen, P, s, "worried" if expr == "scared" else bs, 18, bw)
    elif expr == "sad":
        eye(pen, P, s, -40, ey, "dot", (0, 1)); eye(pen, P, s, 40, ey, "dot", (0, 1))
        _brows(pen, P, s, "worried", 6, bw)
    elif expr == "angry":
        eye(pen, P, s, -40, ey, "dot"); eye(pen, P, s, 40, ey, "dot")
        _brows(pen, P, s, "angry", 0, bw + 2)
    elif expr == "evil":
        eye(pen, P, s, -38, ey, "evil"); eye(pen, P, s, 38, ey, "evil")
        _brows(pen, P, s, "angry", 0, bw + 2)
    elif expr == "puzzled":
        eye(pen, P, s, -42, ey, "wide"); eye(pen, P, s, 40, ey + 14, "squint")
        _brows(pen, P, s, "puzzled", 0, bw)
    if L["lashes"] and expr not in ("grin", "laugh"):
        for ex in (-40, 40):
            sg = 1 if ex > 0 else -1
            for k in range(3):
                pen.line(P.pts([(ex + sg * (6 + k * 6), ey - 18 + k * 2), (ex + sg * (14 + k * 8), ey - 30 + k * 4)]), 3 * s, amp=0.4)
    # nose
    if L["nose"] == "big":
        pen.poly(P.pts([(-6, -452), (-22, -410), (-30, -398), (-14, -388), (0, -394), (14, -388), (30, -398), (20, -412), (6, -452)]), tuple(max(0, c - 22) for c in sk), 5 * s, amp=1.2)
    elif L["nose"] == "small":
        pen.line(P.pts([(4, -430), (-6, -405), (8, -402)]), 4 * s)
    else:
        pen.line(P.pts([(5, -440), (-10, -400), (12, -396)]), 5 * s)
    if L["mustache"]:
        pen.poly(P.pts([(-46, -378), (-10, -392), (0, -386), (10, -392), (46, -378), (30, -370), (0, -376), (-30, -370)]), L["hair_col"], 3 * s)
    # mouth
    mx, my = 0, -366
    if expr == "talk":
        mouth(pen, P, s, mx, my, L["talk_mouth"], (0.15 + 0.85 * m) if L["talk_mouth"] == "grin" else m)
    elif expr in ("grin", "laugh", "smug"):
        mouth(pen, P, s, mx, my, "grin", max(0.4 if expr != "smug" else 0.2, m))
    elif expr == "shock":
        mouth(pen, P, s, mx, my - 6, "O", m)
    elif expr in ("sad", "scared"):
        mouth(pen, P, s, mx, my, "sad", m)
    elif expr == "angry":
        mouth(pen, P, s, mx, my + 6, "evil" if m > 0.2 else "sad", m)
    elif expr == "evil":
        mouth(pen, P, s, mx, my + 6, "evil", m)
    elif expr == "puzzled":
        mouth(pen, P, s, mx, my, "flat", m)
    if expr in ("sad", "laugh"):
        for sx in ((-50,) if expr == "sad" else (-70, 70)):
            pen.poly(P.pts(ell(sx, -415 + (t * 60) % 40, 7, 11, 8)), (120, 190, 240), 3 * s)
    if expr == "scared":
        pen.poly(P.pts(ell(95, -500 + (t * 50) % 30, 8, 13, 8)), (120, 190, 240), 3 * s)
    if L["lashes"]:
        pen.poly(P.pts(ell(-62, -405, 14, 8, 10)), PINK, 0, amp=0)
        pen.poly(P.pts(ell(62, -405, 14, 8, 10)), PINK, 0, amp=0)
    # hair / headwear
    hcol = L["hair_col"]
    hs = L["hair"]
    if hs == "short":
        pen.poly(P.pts(ell(0, -452, 114, 118, 18, 188, 352) + [(110, -480), (60, -508), (0, -500), (-60, -510), (-110, -480)]), hcol, 4 * s)
    elif hs == "receding":
        pen.poly(P.pts(ell(0, -452, 114, 118, 18, 188, 230) + [(-80, -500), (-108, -470)]), hcol, 3 * s)
        pen.poly(P.pts(ell(0, -452, 114, 118, 18, 310, 352) + [(108, -470), (80, -500)]), hcol, 3 * s)
    elif hs == "curly":
        top = curly_cloud(0, -462, 122, 192, 348, 8, 20)
        pen.poly(P.pts(top + [(112, -470), (70, -492), (25, -500), (-25, -502), (-72, -494), (-112, -470)]), hcol, 4 * s)
    elif hs == "slick":
        pen.poly(P.pts(ell(0, -452, 116, 128, 18, 188, 352) + [(112, -470), (60, -522), (0, -528), (-60, -520), (-112, -470)]), hcol, 4 * s)
        pen.poly(P.pts([(-70, -545), (-20, -600), (40, -606), (95, -575), (112, -530), (60, -555), (0, -560), (-50, -540)]), hcol, 4 * s)
    elif hs == "long":
        pen.poly(P.pts(ell(0, -452, 118, 122, 18, 185, 355) + [(112, -440), (60, -500), (0, -515), (-70, -495), (-112, -440)]), hcol, 4 * s)
    elif hs == "spiky":
        pts = [(-112, -470)]
        for i in range(9):
            a = math.radians(190 + 160 * (i + 0.5) / 9)
            pts.append((140 * math.cos(a), -440 + 150 * math.sin(a)))
            a2 = math.radians(190 + 160 * (i + 1) / 9)
            pts.append((110 * math.cos(a2), -440 + 110 * math.sin(a2)))
        pen.poly(P.pts(pts + [(112, -470), (0, -500)]), hcol, 4 * s)
    elif hs == "bald":
        pen.line(P.pts(ell(-30, -520, 30, 14, 8, 200, 300)), 5 * s, WHITE, amp=0.5)
    elif hs == "hijab":
        outer = ell(0, -432, 126, 150, 24, 180, 360)
        inner = ell(0, -425, 98, 118, 24, 360, 180)
        pen.poly(P.pts(outer + inner), hcol, 5 * s)
    if L["cap_col"] and hs != "hijab":
        pen.poly(P.pts(ell(0, -500, 112, 72, 20, 180, 360) + [(112, -500)]), L["cap_col"], 6 * s)
        pen.poly(P.pts([(20, -508), (180, -508), (175, -488), (20, -490)]), L["cap_col"], 6 * s)
    if L["glasses"] or L["sunglasses"]:
        g = INK if L["sunglasses"] else None
        for ex in (-40, 40):
            if g:
                pen.poly(P.pts(ell(ex, ey + 2, 30, 24, 14)), INK, 5 * s)
            else:
                pen.line(P.pts(ell(ex, ey + 2, 30, 26, 16)), 5 * s, closed=True)
        pen.line(P.pts([(-10, ey - 4), (10, ey - 4)]), 5 * s)
    # front arm
    rp = PERSON_POSES[pose]
    if pose == "talk":
        wv = math.sin(t * 9 + x) * 26 + m * 20
        rp = [(rp[0][0], rp[0][1] + wv * .3), (rp[1][0] + wv * .5, rp[1][1] + wv)]
    elif pose == "wave":
        k = math.sin(t * 13) * 30
        rp = [rp[0], (rp[1][0] + k, rp[1][1])]
    elif pose == "beckon":
        k = math.sin(t * 12) * 18
        rp = [rp[0], (rp[1][0] - k, rp[1][1] - abs(k))]
    rp = [(rp[0][0] + 80 * (wd - 1), rp[0][1]), (rp[1][0] + 80 * (wd - 1), rp[1][1])]
    arm(pen, P, s, (80 * wd, -280), rp[0], rp[1], sleeve, sk)
    if pose in ("phone", "selfie") or prop == "phone":
        draw_phone(pen, P(rp[1][0] - 6, rp[1][1] - 20), s)
    if prop == "money":
        draw_money_stack(pen, P(rp[1][0] + 20, rp[1][1] - 10), s * 0.8)
    return P(0, -430)


# Ready-made looks (reuse / tweak per story). Saad + the thief keep their dedicated functions too.
LOOKS = {
    "fan_thief": dict(skin="white", hair="none", cap_col=RED, shirt_col=(235, 235, 235), stripes=INK, pants_col=(60, 60, 70), shoes_col=(120, 70, 40)),
    "office_guy": dict(skin="light", hair="short", shirt_col=WHITE, tie_col=BLUE, pants_col=(70, 70, 80), glasses=True),
    "baladi_man": dict(skin="tan", hair="short", hair_col=(30, 30, 30), mustache=True, dress_col=(150, 120, 90)),   # galabeya
    "hajja": dict(skin="tan", hair="hijab", hair_col=(80, 50, 90), dress_col=(60, 60, 70), lashes=True),
    "girl": dict(skin="light", hair="long", hair_col=(70, 40, 25), shirt_col=(240, 130, 160), pants_col=(70, 90, 150), lashes=True),
    "hijabi_girl": dict(skin="light", hair="hijab", hair_col=(230, 120, 140), shirt_col=(250, 220, 120), pants_col=(70, 90, 150), lashes=True),
    "cop": dict(skin="medium", hair="short", mustache=True, shirt_col=(235, 235, 225), pants_col=INK, cap_col=INK),
    "big_guy": dict(skin="brown", hair="bald", beard="full", hair_col=(25, 25, 25), shirt_col=(200, 60, 50), wide=1.3, brow_style="thick"),
    "kid": dict(skin="light", hair="spiky", hair_col=(50, 35, 25), shirt_col=GREEN, pants_col=BLUE),
}
