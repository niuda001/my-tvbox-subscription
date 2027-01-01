@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "UV_CACHE_DIR=E:\AI-Cache\uv"
set "PYTHONUTF8=1"

echo === [1/3] 构建今日最佳线路（每频�?1 条） ===
"D:\GitHubCode\tv-source\.venv\Scripts\python.exe" -u build.py --out output --per 1 --workers 40 --timeout 5 --min-channels 30
if errorlevel 1 (
    echo [STOP] 可用频道不足 30，保留上次列表，不推送�?    exit /b 1
)

echo === [2/3] 提交变更 ===
git add output
git diff --staged --quiet
if errorlevel 1 (
    git commit -m "chore: update tv.m3u %date% %time%"
) else (
    echo 无变化，跳过提交
    exit /b 0
)

echo === [3/3] 推送到 Gitee ===
git -c credential.helper=manager-core push origin main
if errorlevel 1 (
    echo [ERROR] 推送失败，请检�?Gitee 凭据或网�?    exit /b 1
)
echo === DONE ===
