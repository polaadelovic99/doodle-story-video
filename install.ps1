# doodle-story-video - Windows setup for Claude Code
# Run from the cloned folder:  powershell -ExecutionPolicy Bypass -File .\install.ps1
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$expected = Join-Path $HOME ".claude\skills\doodle-story-video"
if ((Resolve-Path $here).Path -ine $expected) {
    Write-Warning "This folder should be $expected so Claude Code finds the skill. Clone it there (see README)."
}

# Python
$py = $null
if (Get-Command py -ErrorAction SilentlyContinue) { $py = @("py", "-3") }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = @("python") }
if (-not $py) {
    Write-Host "Python not found. Installing with winget..."
    winget install -e --id Python.Python.3.12
    Write-Host "Close and reopen PowerShell, then run install.ps1 again."
    exit 1
}

# ffmpeg
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "ffmpeg not found. Installing with winget..."
    winget install -e --id Gyan.FFmpeg
    Write-Host "Close and reopen PowerShell (so ffmpeg is on PATH), then run install.ps1 again."
    exit 1
}

# Python env + packages (pillow, numpy, arabic-reshaper, python-bidi, faster-whisper)
$pyExe = $py[0]
$pyArgs = @($py | Select-Object -Skip 1) + @((Join-Path $here "scripts\setup.py"))
& $pyExe @pyArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host ""
Write-Host "Done. Restart Claude Code; the skill 'doodle-story-video' will show up."
