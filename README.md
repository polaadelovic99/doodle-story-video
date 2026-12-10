# doodle-story-video — Claude Code skill

Turns a story clip (video or audio, Egyptian/Arabic) into a vertical **1080×1920 hand-drawn doodle cartoon** for TikTok / Reels / Facebook:
lip-sync from the voice, speech bubbles, Arabic subtitles, camera punches, and the hero drawn as a caricature from a photo.

You give Claude: the clip, the text split by speaker, the character list, and a photo of the hero. Claude builds the characters, shows you a preview, and renders the MP4.

---

## Install on Windows

**1. Install the tools** (PowerShell, once):

```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg
```
Close and reopen PowerShell after this so `git`, `py` and `ffmpeg` are on PATH.
You also need [Claude Code](https://docs.claude.com/en/docs/claude-code) installed and signed in.

**2. Clone the skill into Claude's skills folder:**

```powershell
git clone https://github.com/polaadelovic99/doodle-story-video.git "$HOME\.claude\skills\doodle-story-video"
cd "$HOME\.claude\skills\doodle-story-video"
```

**3. Run the installer** (creates a Python env and installs Pillow, NumPy, Arabic text shaping and faster-whisper):

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

It ends with `Done.` and prints the Arabic font it found (normally `C:\Windows\Fonts\arialbd.ttf`).

**4. Restart Claude Code.** Type `/doodle-story-video` or just ask for a cartoon video; the skill loads by itself.

## Install on macOS / Linux

```bash
brew install ffmpeg            # Linux: sudo apt install ffmpeg
git clone https://github.com/polaadelovic99/doodle-story-video.git ~/.claude/skills/doodle-story-video
~/.claude/skills/doodle-story-video/install.sh
```

## Update

```powershell
cd "$HOME\.claude\skills\doodle-story-video"; git pull
```

---

## How to use

In Claude Code, send something like:

> اعمل فيديو كرتون من القصة دي
> الفيديو: C:\Users\me\Downloads\story.mp4
> الشخصيات: أحمد (البطل) - صاحبه - أمه
> الكلام:
> أحمد: ...
> صاحبه: ...
> صورة البطل: C:\Users\me\Downloads\ahmed.jpg

Claude will:
1. Pull the audio out of the clip and time every line.
2. Draw the cast (hero as a caricature from the photo) and show you a character sheet. Approve or ask for changes.
3. Storyboard the scenes and show preview stills.
4. Render the final MP4 into your Downloads folder.

Each story gets its own project folder (`~/Videos/doodle-videos/<name>` on Windows, `~/Movies/doodle-videos/<name>` on Mac), so later tweaks are quick re-renders.

## Troubleshooting

| problem | fix |
|---|---|
| `ffmpeg not found` | `winget install -e --id Gyan.FFmpeg`, then **reopen** the terminal and Claude Code |
| Arabic shows as boxes □ | set env var `DOODLE_FONT` to a bold font with Arabic glyphs, e.g. `C:\Windows\Fonts\tahomabd.ttf` |
| First transcription is slow | faster-whisper downloads the model (~1.6 GB) once; later runs are faster. An NVIDIA GPU is used automatically if CUDA is installed |
| Skill doesn't show in Claude Code | folder must be exactly `%USERPROFILE%\.claude\skills\doodle-story-video` with `SKILL.md` inside; restart Claude Code |

## What's inside

```
SKILL.md                 instructions Claude follows
scripts/engine.py        renderer (lip-sync, scenes, subtitles, ffmpeg)
scripts/doodle.py        drawing kit + draw_person caricature builder
scripts/transcribe.py    word timestamps + pauses (mlx-whisper on Apple Silicon, faster-whisper elsewhere)
scripts/setup.py         Python env setup (cross-platform)
references/api.md        drawing / scene API reference
examples/harami_sahbi.py a complete 92-second story
```

Note: audio taken from TV shows may get copyright claims on TikTok / Facebook.
