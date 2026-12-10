"""Timing helper for aligning a transcript to audio (works with video files too).

    python transcribe.py AUDIO_OR_VIDEO OUT_DIR [--prompt "context words"] [--model turbo|large|<name>] [--no-whisper]

Writes OUT_DIR/words.txt  (whisper word timestamps: 'start end word')
       OUT_DIR/pauses.txt (silences >= 0.18 s from loudness: 'start end')
Backend: mlx-whisper on Apple Silicon, faster-whisper elsewhere (Windows/Linux).
Whisper is weak on Egyptian dialect, so treat words as anchors only; the user's own transcript is the truth.
Cut cues at pauses; a speaker change almost always sits on a pause.
"""
import sys, os, wave, subprocess
import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # Windows consoles
except Exception:
    pass

args = sys.argv[1:]
audio, out = args[0], args[1]
os.makedirs(out, exist_ok=True)
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d

wav = os.path.join(out, "audio16.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)

# ---- pauses from loudness
w = wave.open(wav)
sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop = sr // 100
env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
thr = max(np.percentile(env, 15) * 2.0, 0.01)
quiet = env < thr
pauses, i = [], 0
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if (j - i) >= 18:
            pauses.append((i / 100, j / 100))
        i = j
    else:
        i += 1
with open(os.path.join(out, "pauses.txt"), "w", encoding="utf-8") as f:
    for a, b in pauses:
        f.write(f"{a:.2f} {b:.2f}\n")
print(f"duration {len(x) / sr:.2f}s, {len(pauses)} pauses -> pauses.txt")

# ---- whisper words
if "--no-whisper" not in args:
    prompt = opt("--prompt", "حكاية باللهجة المصرية")
    model = opt("--model", "turbo")
    segs = []   # (start, end, text, [(ws, we, word)])
    try:
        import mlx_whisper
        repo = {"turbo": "mlx-community/whisper-large-v3-turbo", "large": "mlx-community/whisper-large-v3-mlx"}.get(model, model)
        r = mlx_whisper.transcribe(wav, path_or_hf_repo=repo, language="ar", word_timestamps=True,
                                   initial_prompt=prompt, condition_on_previous_text=False, temperature=0.0)
        for s in r["segments"]:
            segs.append((s["start"], s["end"], s["text"], [(wd["start"], wd["end"], wd["word"]) for wd in s.get("words", [])]))
    except ImportError:
        from faster_whisper import WhisperModel
        name = {"turbo": "large-v3-turbo", "large": "large-v3"}.get(model, model)
        m = WhisperModel(name, device="auto", compute_type="int8")   # audio passed as array: avoids PyAV decode issues
        it, _ = m.transcribe(x, language="ar", word_timestamps=True, initial_prompt=prompt,
                             condition_on_previous_text=False, temperature=0.0)
        for s in it:
            segs.append((s.start, s.end, s.text, [(wd.start, wd.end, wd.word) for wd in (s.words or [])]))
    with open(os.path.join(out, "words.txt"), "w", encoding="utf-8") as f:
        for _, _, _, words in segs:
            for ws, we, wd in words:
                f.write(f"{ws:.2f} {we:.2f} {wd.strip()}\n")
    for a, b, text, _ in segs:
        print(f"{a:6.2f}-{b:6.2f} {text}")
