"""Create / verify the Python env for doodle-story-video. Idempotent, works on macOS, Windows, Linux.

    python setup.py          # (Windows: py setup.py)
Last line printed is the env's python, e.g.  PY=C:\\Users\\me\\.cache\\doodle-story-video\\venv\\Scripts\\python.exe
"""
import os, sys, subprocess, platform, shutil, venv

VENV = os.path.join(os.path.expanduser("~"), ".cache", "doodle-story-video", "venv")
WIN = os.name == "nt"
PY = os.path.join(VENV, "Scripts" if WIN else "bin", "python.exe" if WIN else "python")
APPLE_SILICON = sys.platform == "darwin" and platform.machine() == "arm64"
WHISPER = "mlx-whisper" if APPLE_SILICON else "faster-whisper"
PKGS = ["pillow", "numpy", "arabic-reshaper", "python-bidi", WHISPER]
CHECK = "import PIL, numpy, arabic_reshaper, bidi, " + ("mlx_whisper" if APPLE_SILICON else "faster_whisper")


def ok():
    return os.path.exists(PY) and subprocess.run([PY, "-c", CHECK], capture_output=True).returncode == 0


if sys.version_info < (3, 9):
    sys.exit("Python 3.9+ needed")
if not ok():
    print("creating env:", VENV)
    if not os.path.exists(PY):
        venv.create(VENV, with_pip=True)
    subprocess.run([PY, "-m", "pip", "install", "-q", "--upgrade", "pip"], check=True)
    subprocess.run([PY, "-m", "pip", "install", "-q"] + PKGS, check=True)
if not shutil.which("ffmpeg"):
    print("WARNING: ffmpeg not on PATH. Windows: winget install Gyan.FFmpeg  |  macOS: brew install ffmpeg  (then reopen the terminal)")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    r = subprocess.run([PY, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import doodle; print(doodle.FONT_PATH)",
                        os.path.dirname(os.path.abspath(__file__))], capture_output=True, text=True)
    print("arabic font:", r.stdout.strip() or r.stderr.strip().splitlines()[-1])
except Exception as e:
    print("font check failed:", e)
print("PY=" + PY)
