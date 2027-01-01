$ErrorActionPreference = 'Stop'
$taskName = 'TVBox订阅每日更新'
$bat = Join-Path $PSScriptRoot 'update.bat'

Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

$action = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c `"$bat`""
$triggers = @(
    (New-ScheduledTaskTrigger -Daily -At '06:00'),
    (New-ScheduledTaskTrigger -Daily -At '18:00')
)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $triggers -Settings $settings -Principal $principal -Force | Out-Null
Write-Output "Registered: $taskName"
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName, State, NextRunTime | Format-List
