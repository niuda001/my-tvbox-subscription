@echo off
cd /d "%~dp0"
set "UV_CACHE_DIR=E:\AI-Cache\uv"
set "PYTHONUTF8=1"

echo === [1/3] Build best lines (1 per channel) ===
"D:\GitHubCode\tv-source\.venv\Scripts\python.exe" -u build.py --out output --per 1 --workers 40 --timeout 5 --min-channels 30
if errorlevel 1 (
    echo [STOP] Less than 30 channels, keep previous output.
    exit /b 1
)

echo === [2/3] Commit changes ===
git add output
git diff --staged --quiet
if errorlevel 1 (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0commit.ps1"
) else (
    echo No change, skip commit.
    exit /b 0
)

echo === [3/3] Push to Gitee ===
git push origin main
if errorlevel 1 (
    echo [ERROR] Push failed.
    exit /b 1
)
echo === DONE ===
