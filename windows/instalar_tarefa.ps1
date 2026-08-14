[CmdletBinding()]
param(
    [switch]$Remover
)

$ErrorActionPreference = 'Stop'
$TaskName = 'Bot Egress SSH Tunnel'
$ProjectRoot = Split-Path $PSScriptRoot -Parent
$TunnelScript = Join-Path $PSScriptRoot 'iniciar_tunel.ps1'

$currentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal($currentIdentity)
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Abra o PowerShell como Administrador e execute este script novamente.'
}

if ($Remover) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host 'Tarefa removida.'
    exit 0
}

$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$TunnelScript`""
$trigger = New-ScheduledTaskTrigger -AtLogOn
$userId = "$env:USERDOMAIN\$env:USERNAME"
$principal = New-ScheduledTaskPrincipal -UserId $userId -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Description 'SOCKS SSH local para bots autorizados' -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName
Write-Host "Tarefa '$TaskName' criada para $userId e iniciada."
