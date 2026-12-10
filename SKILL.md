---
name: doodle-story-video
description: Turn a story clip (video or audio: Egyptian/Arabic comedy bit, TV interview anecdote, podcast, voice note) into a vertical 1080x1920 hand-drawn "rage-comic / meme-face doodle" cartoon video with lip-sync, speech bubbles and Arabic subtitles, ready for TikTok, Reels and Facebook. Each story has its own characters; the hero is drawn as a caricature from a photo the user sends. Use this whenever the user gives a video or audio story (mp4/mov/mp3/m4a/wav), a transcript and/or character photos and wants it animated, says things like "اعمل فيديو كرتون من الصوت ده", "حوّل القصة دي لفيديو", "زي فيديوهات زهران كوميكس", "فيديو رسوم للتيك توك", or asks to tweak a previous doodle video (characters, subtitles, speed, look of a person) — even if they don't say "skill" or "doodle".
---

# Doodle story video

Story clip (video or audio) + transcript + character list + hero photo in → animated doodle cartoon MP4 out. Every story has different characters; nothing is tied to one person. Everything reusable is already built:

| file | what |
|---|---|
| `scripts/setup.py` | env check/creation (`~/.cache/doodle-story-video/venv`), idempotent, mac + Windows; prints `PY=...` |
| `scripts/engine.py` | renderer: audio loudness → lip-sync, scenes, subtitles, header, end card, ffmpeg, stills preview |
| `scripts/doodle.py` | drawing kit: wobbly pen, faces, `draw_person` (any character from a look dict), props, bubbles |
| `scripts/transcribe.py` | word timestamps + pauses, to put times on the user's transcript |
| `examples/harami_sahbi.py` | one finished story (92 s, 3 speakers, 19 scenes) — template for structure/scene patterns only; its characters (Saad, thief) are that story's, swap them for `draw_person` |
| `references/api.md` | every helper, pose, expression, look, coordinate rule. Read before writing scenes. |

`SKILL_DIR=~/.claude/skills/doodle-story-video`. Python of the env: macOS/Linux `~/.cache/doodle-story-video/venv/bin/python`, Windows `~/.cache/doodle-story-video/venv/Scripts/python.exe` (the last line of `setup.py` prints it). On Windows Claude Code's shell is Git Bash, so the bash commands below work as written; use `python`/`py` instead of `python3`.

## Who the user is / what they like

- Talks Egyptian Arabic; answer in Egyptian Arabic, short.
- Makes several of these a day → be fast, ask only what's missing, show previews early.
- Each story the user sends: **the source video** (or audio), **the spoken text split by speaker**, **who the characters are**, and **a photo of the hero** to caricature.
- Wants: subtitles ON but **without speaker names**; snappy motion (24 fps, bubbles pop, camera punches); hero recognisable from the photo.
- Can't find files from relative paths → always give the **full absolute path** of every deliverable, and copy finals to `~/Downloads/`.

## Workflow

### 1. Intake (one message, only for missing items)
Expected from the user: source video/audio · text split by speaker (truth for subtitles — whisper is bad at Egyptian dialect; if missing, run `transcribe.py` and show the rough text to fix) · character list (who talks, who is only mentioned) · hero photo · optional title (default: file name). Characters without a photo or description → invent a look that fits the role (villain, mother, friend...) and say what you chose.

### 2. Project folder
```bash
python3 $SKILL_DIR/scripts/setup.py     # Windows: py $SKILL_DIR/scripts/setup.py  -> note the PY=... line
P=~/Movies/doodle-videos/<latin-slug>; mkdir -p $P   # Windows: ~/Videos/doodle-videos/<latin-slug>
cp "<video or audio>" $P/source.<ext>
ffmpeg -v error -y -i $P/source.<ext> -vn -c:a aac -b:a 192k $P/story.m4a      # AUDIO = "story.m4a"
cp "<hero photo>" $P/hero.<ext>
cp $SKILL_DIR/examples/harami_sahbi.py $P/story.py   # keep structure, replace title/cues/characters/scenes
# from a video: grab reference frames to see the people, clothes, setting
mkdir -p $P/work/frames && ffmpeg -v error -i $P/source.<ext> -vf "fps=1/5,scale=540:-1" $P/work/frames/f%02d.jpg
```
Each story lives in its own folder so later tweaks ("خلي الترجمة أصفر", "غيّر شكل فلان") are a quick edit + re-render.

### 3. Timing
`cd $P && $PY $SKILL_DIR/scripts/transcribe.py story.mp3 work/timing --prompt "<names/keywords from the story>"`
→ `work/timing/words.txt` + `pauses.txt`. Map each transcript line onto the audio: use whisper words as anchors, cut at pauses (speaker changes sit on pauses). Write `CUES = [(t0, t1, "S", "text"), ...]`; laughter = speaker `"X"`. Cues must not overlap. Listening is impossible, so when unsure, check loudness gaps and keep a line on the side of the pause where the next speaker starts.

### 4. Characters (hero caricature from photo)
Every character is `draw_person(pen, x, y, s, LOOK, expr, m, pose, t=t)` with a look dict; define them at the top of `story.py` (`HERO = dict(...)`).

Caricature recipe (Read the photo + a few `work/frames/*.jpg`):
1. List what makes this person recognisable at thumbnail size: face shape, hair style + colour, facial hair, glasses, skin tone, outfit colours, accessories (chain, bow tie, cap...), nose/ears.
2. Map each to look keys (`face`, `hair`, `hair_col`, `beard`, `mustache`, `glasses`, `skin`, `shirt_col`, `jacket_col`, `bowtie`, `necklace`, `cap_col`, `nose`, `ears`, `wide`, `brow_style`, `talk_mouth`...). Full list in `references/api.md`.
3. Exaggerate 1–2 strongest features (big nose, huge hair, very round face, wide body) — that's what makes it a caricature and not a generic guy.
4. If a signature feature has no option, add it to `draw_person` in `scripts/doodle.py` as a new generic option (new hair style, accessory...), so the next story gets it free. The custom `draw_saad` / `draw_thief` functions show what a fully bespoke character looks like if ever needed.
5. Render a cast sheet (hero + everyone, 3–4 expressions) to `work/cast.png` (snippet in api.md), Read it, then SendUserFile it with a one-line note of the features you picked. Get the OK before storyboarding — changing a look later means re-rendering everything.

Other speakers: same recipe from frames/description; side listener/host → `draw_listener` or a `draw_person` bust in an inset. Recurring people across stories → save their look into `LOOKS` in doodle.py with their name.
Keep characters original drawings; don't copy another channel's characters (e.g. Zahran Comics) — same genre/style is fine.

### 5. Storyboard → SCENES
Plan shots against the cues, then write scene functions (pattern in the example). Rules that made the last video work:
- New shot every ~2–5 s; long monologue → alternate wide / close / split / inset.
- Whoever talks is on screen (inset if needed) with mouth = `talking("K", t)`.
- Listener/reaction speaker → small inset (`inset(...)`) or full-screen close-up for a punchline.
- Phone calls → `split(...)` top/bottom, villain on `dark` background.
- Reveal / shout / threat → `bg_speed` + big shout bubble + `{"shake": 16}`.
- Money, cars, phones → props flying (`draw_bill` loop, `pop()` entrances).
- Laughter cues → laugh split (listener `mood="laugh"` + narrator grin) + `haha()`.
- Bubbles only for punchlines/key phrases (subtitles carry the rest); bubble size `* pop(t, cue_start)`.
- Camera push-in + beat zoom are automatic; return `{"shake": px}` / `{"flash": 0..1}` for hits.

### 6. Preview, then render
```bash
cd $P && $PY $SKILL_DIR/scripts/engine.py story.py work/check.png --stills 2,6,12,...   # 8–12 times covering every scene
```
Read the PNG yourself: overlaps, text boxes (□ = unsupported glyph), characters cut off, empty frames, wrong speaker on screen. Fix, re-preview. Spot-check a tricky part with `--from 20 --to 26` (renders fast). Then full render (~2.5 s per video-second, so run in background for >60 s audio). The output only uses the clip's audio track; the source video is never shown:
```bash
cd $P && $PY $SKILL_DIR/scripts/engine.py story.py "work/<title> v1.mp4"
cp "work/<title> v1.mp4" ~/Downloads/
```
Verify with `ffprobe` (duration = audio, 1080x1920, audio stream present), send with SendUserFile, and state the full absolute path (e.g. `/Users/<name>/Downloads/<title> v1.mp4` or `C:\Users\<name>\Downloads\<title> v1.mp4`). Bump version on each re-render; never overwrite a version the user already has.

Flags: `--nosubs` (no subtitles), `--names` (name tags on subtitles — user said no by default), custom story flags via `engine.ARGS` (example: `--curly`).

## Gotchas (already solved — don't relearn)
- Fonts auto-picked per OS (`doodle.FONT_PATH`: Geeza Pro on mac, Arial Bold on Windows; override env `DOODLE_FONT`). Geeza Pro has no Latin digits/`!?:()`. `ar()` converts digits to Arabic-Indic and strips `: ( ) !`; `pen.text` draws a trailing `!` with a Latin font; Latin `?` needs `arabic=False`.
- This ffmpeg has no `drawtext`/`subtitles` filters → all text is drawn in PIL. Use `-fps_mode`, not `-vsync`.
- Font size 0 crashes PIL: `pop()` returns 0 before its start time, `bubble()` clamps ≥10 — keep sizes `base * pop(...)` inside the cue's time window.
- Panels: draw inside `panel()/inset()/split()` callbacks in panel coords, otherwise characters spill over frames.
- Audio from TV shows may get copyright-claimed on TikTok/Facebook — mention once per new source, not every time.
