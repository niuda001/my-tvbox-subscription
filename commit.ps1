$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$stamp = Get-Date -Format 'yyyy-MM-dd HH:mm'
git commit -m "chore: update tv.m3u $stamp"
