"""Worked example: «الحرامي صاحبي» — Saad El-Soghayar tells how a "fan" asked for a selfie then robbed his Hummer.
92 s, 3 speakers + laughter. Render:  python engine.py harami_sahbi.py out.mp4  [--curly]
Copy this file as the starting point for a new story; keep the scene vocabulary, change CUES/SCENES/characters."""
from engine import *
import doodle

TITLE = "الحرامي صاحبي"
AUDIO = "story.mp3"
END_TEXT = "تابعنا للمزيد"
# S = سعد (narrator), T = الحرامي, L = المستمع, X = ضحك (laughter, Saad's mouth moves)
SPEAKERS = {"S": ("سعد", (250, 222, 120)), "T": ("الحرامي", (250, 190, 190)), "L": ("المستمع", (190, 215, 250)), "X": ("", (230, 230, 230))}
LAUGHERS = {"S"}


def setup():
    doodle.SAAD_LOOK = "curly" if "--curly" in ARGS else "classy"   # user picked "classy" (black shirt + bow tie)


def mS(t): return talking("S", t)
def mT(t): return talking("T", t)
def mL(t): return talking("L", t)


# user-supplied transcript, aligned by hand to word timestamps + pauses
CUES = [
    (0.00, 1.70, "S", "أصل كنت اتثبت قبل كده على الكوبري"),
    (1.75, 3.10, "L", "ما فاهم.. فاهم"),
    (3.10, 4.10, "S", "قابلني واحد…"),
    (4.10, 6.00, "T", "يا نجم صورة"),
    (6.40, 7.00, "S", "قدام"),
    (7.05, 8.60, "T", "يا نجم صورة"),
    (8.70, 10.70, "S", "إحنا ماشيين على الدائري، كان معايا العربية الهامر"),
    (10.70, 12.60, "S", "رحت راكن بقى.. تعالى يا أبو الكباتن، قال لي:"),
    (12.65, 14.00, "T", "طلّع يلا"),
    (14.00, 15.05, "L", "يا نهار أبيض!"),
    (15.05, 15.70, "S", "أبو الكباتن.."),
    (15.70, 16.55, "T", "خلّص يلا"),
    (16.55, 19.10, "S", "حضرتك عايز إيه؟ اهدى يا أبو الكباتن طيب.. طب التليفون"),
    (19.10, 19.85, "T", "كل حاجة ياه"),
    (19.85, 21.60, "S", "عايز أعمل فيها مجرم"),
    (21.60, 23.40, "S", "قولتله: على فكرة كده.."),
    (23.40, 25.15, "T", "خلّص يلا، مين دري مين بين!!"),
    (25.20, 26.90, "S", "هو شتم.. شتيمة! لا يا ريس"),
    (26.90, 28.50, "L", "متشتمش"),
    (28.60, 29.80, "S", "طب أجيلك فين يا ريس؟"),
    (29.80, 30.45, "S", "طب العربية؟"),
    (30.45, 31.20, "T", "اقعد ياد"),
    (31.20, 33.75, "L", "العربية عمالة تكركر"),
    (33.75, 34.50, "S", "يا أبو الكباتن"),
    (34.50, 35.50, "T", "امشي ياه"),
    (35.50, 38.10, "X", "(ضحك)"),
    (38.10, 40.60, "S", "هنا يا ردي بقى.. دفعت 100 ألف جنيه"),
    (40.65, 41.65, "L", "ورجعت العربية"),
    (41.70, 43.90, "S", "جابوني بقى يا ريس.. تليفون وجيه"),
    (43.90, 44.60, "S", "ألو"),
    (44.60, 47.20, "S", "قلت له: أنا بقى عايز إيه؟ إن هو زعلان برضو عشان شكلي برضو"),
    (47.20, 49.70, "S", "قولتله: على فكرة، وربنا ما هتعدي"),
    (49.75, 50.95, "T", "ولا يا ابن الـ..."),
    (51.00, 52.60, "S", "يا عم، أنا بضحك معاك"),
    (53.80, 55.70, "S", "وحياة أبوك العربية فين طيب يا أبو الكباتن؟"),
    (55.75, 57.15, "T", "خلاص يلا، هنقولك دلوقتي"),
    (57.20, 58.45, "S", "لقيتها في الجيزة في جراج"),
    (58.50, 61.90, "L", "مركونة وزي الفل وبتتغسل وبتاع وكل زي الفل"),
    (62.00, 63.70, "S", "مين اتثبت تاني بعدي؟"),
    (63.75, 64.15, "L", "مين؟"),
    (64.15, 64.90, "S", "أخويا ناجي"),
    (64.90, 67.10, "X", "(ضحك كتير)"),
    (67.10, 68.70, "S", "كان رقم الحرامي معايا"),
    (68.70, 70.10, "S", "قلت: لما أكلمه يمكن يرد"),
    (70.60, 71.40, "S", "أبو الكبااااتن"),
    (71.40, 72.75, "T", "إيه يا نجم، عامل إيه وبتاع؟"),
    (72.80, 74.50, "S", "بقولك إيه؟ عربية أخويا اتسرقت"),
    (74.55, 75.00, "T", "فيييييين؟"),
    (75.05, 75.90, "S", "معدية عثمان"),
    (75.95, 77.00, "T", "ساعة وأكلمك"),
    (77.70, 79.60, "T", "خلاص يا نجم، 30 ألف جنيه؟"),
    (79.60, 81.50, "X", "(ضحك كتير)"),
    (81.50, 83.40, "S", "وأنا يا ريس إيه.. إيه؟"),
    (83.45, 84.35, "L", "إنتو كنتو زباين يعني"),
    (84.40, 88.40, "S", "بس إيه بقى!! بكلم ناجي أخويا إن أنا إيه؟ جبتهالك جبتهالك"),
    (88.50, 90.40, "L", "حرامي زميلي"),
    (90.50, 92.60, "S", "أنا لسه مشتول زي كده"),
]


def listener_inset(img, pen, boil, t, box=(680, 240, 1050, 610), mood="puzzled"):
    def f(p, pw, ph):
        cream(p, pw, ph)
        draw_listener(p, pw / 2, ph / 2 + 50, 0.78, mL(t), t, qmarks=False, mood=mood)
    panel(img, boil, box, f)
    frame_box(pen, box)


# ---------------------------------------------------------------- scenes
# ---------------------------------------------------------------- scenes
def sc_intro(img, pen, t, lt, boil):
    bg_street(pen)
    draw_saad(pen, 360, GROUND, 1.1, "talk", mS(t), "talk", t=t)
    if lt < 3.0:
        pen.poly([(220, GROUND + 18), (500, GROUND + 18), (500, GROUND + 88), (220, GROUND + 88)], (250, 220, 90), 5)
        pen.text((360, GROUND + 55), "سعد الصغير", 48)
    if t >= 3.0:
        k = ease((t - 3.0) / 0.9)
        tx = lerp(1300, 790, k)
        hop_y = -abs(math.sin(t * 14)) * 22 * (1 - k)
        draw_thief(pen, tx, GROUND + hop_y, 1.2, "nice", mT(t), "wave", t=t)
        if t > 4.0:
            pen.poly([(650, GROUND + 18), (930, GROUND + 18), (930, GROUND + 88), (650, GROUND + 88)], (235, 235, 235), 5)
            pen.text((790, GROUND + 55), "المعجب", 48)
        if 4.1 <= t < 6.4:
            bubble(pen, 700, 420, "يا نجم صورة!", 60 * pop(t, 4.1), tail=(780, 600))
    if 1.75 <= t < 3.1:
        listener_inset(img, pen, boil, t)


def sc_selfie(img, pen, t, lt, boil):
    bg_street(pen)
    k = pop(t, 10.2, 0.25)
    if k > 0:
        draw_hummer(pen, 560, GROUND - 60, 1.0 * k)
    draw_saad(pen, 380, GROUND + 20, 1.1, "grin", mS(t), "hug", t=t)
    draw_thief(pen, 690, GROUND + 20, 1.2, "nice", mT(t), "selfie", t=t)
    if 7.05 <= t < 8.6:
        bubble(pen, 760, 400, "يا نجم صورة!", 60 * pop(t, 7.05), tail=(760, 600))
    if 10.4 < t < 11.7:
        bubble(pen, 300, 400, "الهامر!", 64 * pop(t, 10.4), tail=(330, 640))
    fl = 0.0
    for ft in (7.3, 8.1):
        if 0 <= t - ft < 0.3:
            fl = 1 - (t - ft) / 0.3
    if fl > 0.3:
        flash_lines(pen, 880, 500, 60, 170, col=(255, 210, 50), w=10)
    return {"flash": fl}


def sc_invite(img, pen, t, lt, boil):
    bg_street(pen, cityx=-60)
    draw_hummer(pen, 1010, GROUND, 0.9)
    draw_saad(pen, 250, GROUND, 1.1, "talk", mS(t), "talk", t=t)
    draw_thief(pen, 610, GROUND, 1.2, "nice", mT(t), "beckon", t=t)


def sc_reveal(img, pen, t, lt, boil, turn=True):
    is_evil = (not turn) or lt > 0.12
    bg_speed(pen, (205, 40, 40) if is_evil else (230, 230, 230), t=t)
    z0 = pen.cam[2]
    if turn:
        pen.cam = (0, 0, z0 * (1 + 0.12 * ease(lt / 0.5)))
    draw_thief(pen, 540, 2150, 2.3, "evil" if is_evil else "nice", mT(t), "idle", t=t)
    pen.cam = (0, 0, 1.0)
    for a, b, txt in [(12.65, 14.0, "طلّع يلّا!"), (15.7, 16.6, "خلّص يلّا!")]:
        if a <= t < b:
            bubble(pen, 540, 330, txt, 84 * pop(t, a), shout=True, col=(255, 240, 120))
    if not turn:
        box = (30, 1150, 420, 1540)
        panel(img, boil, box, lambda p, pw, ph: draw_saad(p, pw / 2, ph + 170, 0.8, "shock" if t < 16.6 else "talk", mS(t), "shock", t=t))
        frame_box(pen, box)
    return {"shake": 16 * max(0, 1 - lt / 0.9) * (1 if turn else 0.5) + (8 if mT(t) > 0.7 else 0)}


def sc_reveal2(img, pen, t, lt, boil):
    return sc_reveal(img, pen, t, lt, boil, turn=False)


def sc_listener(img, pen, t, lt, boil, mood="puzzled"):
    bg_room(pen)
    pen.line([(0, 1290), (1080, 1290)], 5, SKETCH)
    draw_listener(pen, 540, 960, 1.9, mL(t), t, mood=mood)


def sc_nahar(img, pen, t, lt, boil):
    sc_listener(img, pen, t, lt, boil)
    bubble(pen, 330, 340, "يا نهار أبيض!", 66 * pop(t, 14.0), tail=(420, 560))
    return {"shake": 6 if lt < 0.3 else 0}


def sc_takarkar(img, pen, t, lt, boil):
    sc_listener(img, pen, t, lt, boil)
    bubble(pen, 330, 340, "عمالة تكركر!", 64 * pop(t, 31.2), tail=(420, 560))


def phone_pair(img, pen, t, boil, saad_expr="talk", thief_mode="evil", mid=885):
    def top(p, pw, ph):
        dark(p, pw, ph)
        draw_thief(p, pw / 2 + 60, ph + 230, 1.05, thief_mode, mT(t), "phone", t=t)

    def bottom(p, pw, ph):
        draw_saad(p, pw / 2 - 60, ph + 220, 1.2, saad_expr, mS(t), "phone", t=t)
    split(img, pen, boil, top, bottom, mid)


def sc_negotiate(img, pen, t, lt, boil):
    expr = "shock" if 30.45 <= t else "talk"
    phone_pair(img, pen, t, boil, expr)
    for a, b, txt, xy, shout in [(19.1, 19.85, "كل حاجة!", (300, 420), True), (23.4, 25.2, "خلّص يلّا!", (300, 420), True),
                                 (28.6, 30.4, "طب أجيلك فين يا ريس؟", (700, 960), False), (30.45, 31.2, "اقعد ياد!", (300, 420), True)]:
        if a <= t < b:
            if shout:
                bubble(pen, *xy, txt, 64 * pop(t, a), shout=True, col=(255, 240, 120))
            else:
                bubble(pen, *xy, txt, 52 * pop(t, a), tail=(600, 1120))
    if 26.9 <= t < 28.5:
        listener_inset(img, pen, boil, t, box=(640, 280, 1020, 640))
    return {"shake": 10 if (mT(t) > 0.75) else 0}


def sc_negotiate2(img, pen, t, lt, boil):
    phone_pair(img, pen, t, boil, "talk")
    if t >= 34.5:
        bubble(pen, 300, 420, "امشي ياه!", 68 * pop(t, 34.5), shout=True, col=(255, 240, 120))
    return {"shake": 10 if mT(t) > 0.75 else 0}


def sc_laugh(img, pen, t, lt, boil):
    def top(p, pw, ph):
        cream(p, pw, ph)
        draw_listener(p, pw / 2, ph / 2 + 40, 1.05, rms(t), t, qmarks=False, mood="laugh")

    def bottom(p, pw, ph):
        draw_saad(p, pw / 2, ph + 220, 1.2, "grin", rms(t), "talk", t=t)
    split(img, pen, boil, top, bottom)
    haha(pen, t)


def sc_money1(img, pen, t, lt, boil):
    bg_street(pen)
    if t < 40.65:
        draw_saad(pen, 300, GROUND, 1.1, "sad", mS(t), "give", t=t, prop="money")
        if t >= 39.4:
            draw_thief(pen, 790, GROUND, 1.2, "evil", 0, "take", flip=-1, t=t)
            for i in range(8):
                k = ((t * 2.0 + i / 8) % 1)
                draw_bill(pen, lerp(420, 700, k), 700 - 280 * math.sin(math.pi * k) + i * 8, 0.8, k * 6 + i)
            bubble(pen, 540, 360, "100 ألف جنيه!", 72 * pop(t, 39.4), shout=True, col=(200, 240, 190))
        else:
            draw_thief(pen, 790, GROUND, 1.2, "evil", 0, "idle", flip=-1, t=t)
    else:
        k = ease((t - 40.65) / 0.45)
        hx = lerp(1500, 700, k)
        draw_hummer(pen, hx, GROUND, 0.9, flip=-1)
        if k < 1:
            for i in range(4):
                pen.line([(hx + 320 + i * 40, GROUND - 220 + i * 40), (hx + 420 + i * 40, GROUND - 220 + i * 40)], 5, SKETCH)
        draw_saad(pen, 230, GROUND, 1.1, "grin", mS(t), "shock", t=t)
        listener_inset(img, pen, boil, t)


def sc_call2(img, pen, t, lt, boil):
    bg_room(pen)
    if t < 43.9:
        pen.poly([(560, 1100), (1000, 1100), (980, 1150), (580, 1150)], (170, 120, 80), 5)
        jx = 8 * math.sin(t * 90)
        draw_phone(pen, (780 + jx, 1040), 2.0)
        for r in (110, 160):
            pen.line(ell(780, 1040, r, r * 0.9, 12, 200, 250), 5)
            pen.line(ell(780, 1040, r, r * 0.9, 12, -70, -20), 5)
        draw_saad(pen, 280, GROUND, 1.1, "talk", mS(t), "talk", t=t)
        if t >= 42.7:
            bubble(pen, 720, 560, "ترررن!", 80 * pop(t, 42.7), shout=True, col=(255, 240, 120))
        return {"shake": 3 if t >= 42.7 else 0}
    expr = "shock" if 49.75 <= t < 51.0 else ("grin" if 51.0 <= t < 52.6 else "talk")
    draw_saad(pen, 330, GROUND, 1.15, expr, mS(t), "phone", t=t)
    if t < 44.6:
        bubble(pen, 650, 430, "ألو؟", 66 * pop(t, 43.9), tail=(470, 600))
    box = (620, 720, 1050, 1200)

    def inset(p, pw, ph):
        dark(p, pw, ph)
        draw_thief(p, pw / 2, ph + 260, 0.8, "evil", mT(t), "phone", t=t)
    if t >= 44.6:
        panel(img, boil, box, inset)
        frame_box(pen, box)
    if 49.75 <= t < 50.95:
        bubble(pen, 760, 560, "ولا يا ابن الـ..!", 52 * pop(t, 49.75), shout=True, col=(255, 240, 120))
    return {"shake": 12 if 49.75 <= t < 50.6 else 0}


def sc_garage(img, pen, t, lt, boil):
    def top(p, pw, ph):
        draw_saad(p, pw / 2 - 230, ph + 220, 1.15, "talk", mS(t), "phone", t=t)

    def bottom(p, pw, ph):
        g = GROUND - 750
        p.poly([(80, 40), (pw - 80, 40), (pw - 80, g), (80, g)], (225, 225, 225), 5)
        for yy in range(70, g, 34):
            p.line([(90, yy), (pw - 90, yy)], 3, SKETCH, amp=1)
        p.line([(0, g), (pw, g)], 6)
        if t >= 57.2:
            draw_hummer(p, pw / 2, g + 10, 0.85 * pop(t, 57.2, 0.3), wash=ease((t - 58.5) / 0.8), t=t)
        else:
            p.text((pw / 2, g / 2), "؟", 200, SKETCH)
    split(img, pen, boil, top, bottom, mid=760)
    if t < 55.7:
        bubble(pen, 760, 420, "العربية فين يا أبو الكباتن؟", 40 * pop(t, 53.8), tail=(560, 500))
    elif t < 57.15:
        bubble(pen, 540, 830, "هنقولك دلوقتي!", 52 * pop(t, 55.75), col=(255, 205, 205))
    elif t < 58.45:
        bubble(pen, 540, 830, "في الجيزة.. في جراج!", 50 * pop(t, 57.2), col=(250, 220, 90))
    if t >= 58.5:
        listener_inset(img, pen, boil, t, box=(660, 270, 1030, 630))


def sc_stolen2(img, pen, t, lt, boil):
    if t < 63.75:
        bg_street(pen)
        draw_saad(pen, 540, GROUND, 1.2, "talk", mS(t), "talk", t=t)
        bubble(pen, 540, 400, "مين اتثبت تاني بعدي؟", 56 * pop(t, 62.0), tail=(540, 620))
        return {}
    sc_listener(img, pen, t, lt, boil)
    bubble(pen, 300, 330, "مين؟!", 70 * pop(t, 63.75), tail=(420, 520))
    if t >= 64.15:
        box = (620, 1080, 1040, 1500)
        panel(img, boil, box, lambda p, pw, ph: draw_saad(p, pw / 2, ph + 200, 0.9, "smug", mS(t), "talk", t=t))
        frame_box(pen, box)
        bubble(pen, 820, 990, "أخويا ناجي!", 54 * pop(t, 64.15), tail=(830, 1080))
    return {"shake": 5 if 63.75 <= t < 64.0 else 0}


def sc_call3(img, pen, t, lt, boil):
    def top(p, pw, ph):
        expr = "smug" if t < 70.5 else ("shock" if 74.55 <= t < 75.0 else "talk")
        draw_saad(p, pw / 2 + 200, ph + 220, 1.2, expr, mS(t), "phone", t=t)

    def bottom(p, pw, ph):
        dark(p, pw, ph)
        draw_thief(p, pw / 2 - 40, ph + 230, 1.05, "evil", mT(t), "phone", t=t)
    split(img, pen, boil, top, bottom)
    for a, b, txt, xy, col in [
        (67.1, 70.1, "رقم الحرامي معايا!", (330, 420), (250, 220, 90)),
        (70.6, 71.4, "أبو الكبااااتن!", (330, 420), WHITE),
        (71.4, 72.75, "إيه يا نجم!", (720, 1010), WHITE),
        (72.8, 74.5, "عربية أخويا اتسرقت!", (330, 420), WHITE),
        (74.55, 75.0, "فيييييين؟", (720, 1010), (255, 240, 120)),
        (75.05, 75.9, "معدية عثمان", (330, 420), WHITE),
        (75.95, 77.7, "ساعة وأكلمك!", (720, 1010), WHITE),
    ]:
        if a <= t < b:
            bubble(pen, *xy, txt, 50 * pop(t, a), col=col)


def sc_money2(img, pen, t, lt, boil):
    bg_street(pen)
    draw_saad(pen, 300, GROUND, 1.1, "sad", mS(t), "give", t=t, prop="money")
    draw_thief(pen, 790, GROUND, 1.2, "evil", mT(t), "take", flip=-1, t=t)
    for i in range(5):
        k = ((t * 1.8 + i / 5) % 1)
        draw_bill(pen, lerp(420, 700, k), 700 - 240 * math.sin(math.pi * k), 0.8, k * 6 + i)
    bubble(pen, 540, 360, "30 ألف جنيه؟!", 70 * pop(t, 77.7), shout=True, col=(200, 240, 190))


def sc_customer(img, pen, t, lt, boil):
    bg_street(pen)
    final = t >= 84.4
    draw_saad(pen, 420, GROUND, 1.1, "grin" if final else "talk", mS(t), "talk", t=t)
    draw_thief(pen, 690, GROUND, 1.2, "nice" if final else "evil", mT(t), "hug", t=t)
    if t < 83.4:
        bubble(pen, 330, 420, "وأنا يا ريس إيه؟!", 56 * pop(t, 81.5), tail=(400, 620))
    if 86.4 <= t < 88.4:
        bubble(pen, 330, 420, "جبتهالك جبتهالك!", 56 * pop(t, 86.4), tail=(400, 620))
    if 90.5 <= t:
        bubble(pen, 380, 420, "أنا لسه مشتول زي كده!", 50 * pop(t, 90.5), tail=(420, 620))
    if who(t) == "L":
        listener_inset(img, pen, boil, t)


SCENES = [
    (0.0, 6.4, sc_intro), (6.4, 11.7, sc_selfie), (11.7, 12.65, sc_invite), (12.65, 14.0, sc_reveal),
    (14.0, 15.05, sc_nahar), (15.05, 19.0, sc_reveal2), (19.0, 31.2, sc_negotiate), (31.2, 33.75, sc_takarkar),
    (33.75, 35.5, sc_negotiate2), (35.5, 38.1, sc_laugh), (38.1, 41.7, sc_money1), (41.7, 53.8, sc_call2),
    (53.8, 62.0, sc_garage), (62.0, 64.9, sc_stolen2), (64.9, 67.1, sc_laugh), (67.1, 77.7, sc_call3),
    (77.7, 79.6, sc_money2), (79.6, 81.5, sc_laugh), (81.5, 99.0, sc_customer),
]
