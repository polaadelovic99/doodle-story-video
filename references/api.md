# API cheat sheet

Story files do `from engine import *` (which also re-exports everything from `doodle`).

## Canvas
- Frame 1080x1920, coords in final pixels (engine supersamples 2x internally).
- Header band y 0–215 (title), subtitle band y 1548–1920. Action area ≈ y 230–1540.
- `GROUND = 1450` floor for full-body shots. Characters: `(x, y)` = between the feet; height ≈ 620*s (Saad/person), thief ≈ 660*s.
- Typical scales: wide two-shot s=1.1–1.2 at x≈300 & 790; close-up s=2.3 with y below frame (e.g. y=2150) so only head+chest show.
- Scene fn: `def sc_x(img, pen, t, lt, boil): ... return {"shake": px, "flash": 0..1}` (return optional). `t` = global seconds, `lt` = seconds since scene start.
- `SCENES = [(t0, t1, fn), ...]` covering 0 → end (last t1 can be large, e.g. 999).

## engine helpers
| call | notes |
|---|---|
| `talking("S", t)` | mouth openness 0..1 when S is the current cue speaker (or "X" laughter and S in LAUGHERS) |
| `rms(t)`, `who(t)`, `say(t, a, b)` | raw loudness, current speaker key, a<=t<b |
| `ease(k)`, `lerp(a, b, k)`, `pop(t, t0, dur=.18)` | smoothstep, mix, pop-in with overshoot (0 before t0) |
| `bg_street(pen, cityx=0)`, `bg_room(pen)`, `bg_cafe(pen)` | backgrounds on GROUND; cafe table sits at x 380–700, so put characters at x≈250 and ≈830 |
| `bg_speed(pen, col, t=t)` | radial red speed-lines (reveals / shouts) |
| `haha(pen, t, word="ههههه")` | floating laugh text |
| `label(pen, x, y, "اسم")` | name plate (intro only, optional) |
| `panel(img, boil, box, fn)` / `inset(img, pen, boil, box, fn)` | clipped sub-canvas; `fn(p, pw, ph)` draws in panel coords; inset adds a frame |
| `split(img, pen, boil, top_fn, bottom_fn, mid=885)` | two stacked panels (phone calls, reaction) |
| `dark(p, pw, ph)`, `cream(p, pw, ph)` | panel backgrounds (call in fn first) |
| `SHOUT` | yellow fill for shout bubbles |

## doodle drawing
| call | notes |
|---|---|
| `pen.line(pts, w=6, col=INK, amp=2.2, closed=False)` | wobbly line; amp = wobble |
| `pen.poly(pts, fill, w=6, col=INK)` | filled wobbly shape; w=0 no outline |
| `pen.text((x, y), "نص", size, col=INK, arabic=True)` | centred; Arabic shaped; `arabic=False` for Latin/`?`/digits |
| `ell(cx, cy, rx, ry, n, a0, a1)` | ellipse/arc points |
| `bubble(pen, x, y, "نص", size, tail=(x, y), col=WHITE, shout=False)` | speech bubble; shout = starburst |
| `flash_lines(pen, cx, cy, r0, r1)` | camera-flash rays |
| `draw_phone(pen, (x, y), s)`, `draw_money_stack(pen, (x, y), s)`, `draw_bill(pen, x, y, s, angle)` | props |
| `draw_hummer(pen, x, y, s, flip=1, col=HUMMER, wash=0..1, t=t)` | car (any car: change col); wash = foam |

## Characters
### draw_person(pen, x, y, s, look, expr="talk", m=0, pose="idle", lpose=None, flip=1, t=0, prop=None)
- expr: `talk grin shock sad smug angry evil puzzled laugh scared`
- pose (front arm): `idle talk selfie phone shock give hug facepalm wave beckon point take fist hips`; `lpose` = back arm (default idle; shock raises both)
- prop: `"phone"`, `"money"`; flip=-1 faces left. Returns head point (bubble tail target).
- look keys (all optional, see `DEFAULT_LOOK`):
  `skin` (RGB or light/medium/tan/brown/white) · `hair` short|curly|slick|long|bald|spiky|afro|receding|hijab|none · `hair_col` · `face` oval|round|long|square|pear · `ears` normal|big|none · `blush` ·
  `shirt_col` · `stripes` (RGB) · `jacket_col` · `tie_col` · `bowtie` (True/RGB) · `necklace` (True/RGB) ·
  `pants_col` · `shoes_col` · `dress_col` (galabeya/dress) · `beard` None|stubble|full|goatee · `mustache` · `glasses` · `sunglasses` ·
  `cap_col` · `nose` normal|big|small · `lashes` (feminine) · `wide` (1.3 chubby) · `talk_mouth` talk|grin · `brow_style` normal|worried|thick
- `LOOKS`: fan_thief, office_guy, baladi_man, hajja, girl, hijabi_girl, cop, big_guy, kid — copy + tweak: `dict(LOOKS["cop"], shirt_col=(...))`.

### Dedicated characters (from the first video)
- `draw_saad(pen, x, y, s, expr, m, pose, t=t, prop=None)` — Saad El-Soghayar. `doodle.SAAD_LOOK = "classy"` (slick hair, black shirt, bow tie, bead necklace — user's choice) or `"curly"` (curly hair, lime jacket, yellow shirt). expr: talk grin shock sad smug.
- `draw_thief(pen, x, y, s, mode="nice"|"evil", m, pose, flip, t=t)` — white meme-face, red cap, striped shirt.
- `draw_listener(pen, x, y, s, m, t, qmarks=True, mood="puzzled"|"laugh")` — bust, blue shirt.

## Character sheet snippet (preview new cast)
```python
import sys, os; sys.path.insert(0, os.path.expanduser("~/.claude/skills/doodle-story-video/scripts"))
from doodle import *; from PIL import Image
img = Image.new("RGB", (1080, 1920), PAPER); pen = Pen(img, 1, 1)
for i, e in enumerate(["talk", "grin", "shock", "angry"]):
    draw_person(pen, 140 + i * 265, 900, 0.62, MY_LOOK, e, 0.5, "talk", t=i)
img.save("work/cast.png")
```

## Lip-sync / speakers
Loudness envelope is auto-levelled per recording. A character only moves its mouth while its key is the active cue, so accurate CUES = accurate lip-sync. Body bob also follows `m`.
