$ErrorActionPreference = 'Stop'
$StateDirectory = Join-Path $PSScriptRoot 'state'
$PidFile = Join-Path $StateDirectory 'tunnel-supervisor.pid'
$ProjectRoot = Split-Path $PSScriptRoot -Parent
$EnvFile = Join-Path $ProjectRoot '.env'
$port = 1080
if (Test-Path -LiteralPath $EnvFile) {
    Get-Content -LiteralPath $EnvFile | ForEach-Object {
        if ($_ -match '^\s*EGRESS_PROXY_PORT\s*=\s*(\d+)\s*$') { $port = [int]$matches[1] }
    }
}
if (Test-Path -LiteralPath $PidFile) {
    $supervisorPid = [int](Get-Content -LiteralPath $PidFile -Raw)
    $process = Get-Process -Id $supervisorPid -ErrorAction SilentlyContinue
    if ($process) { Stop-Process -Id $supervisorPid -Force; Write-Host 'Supervisor do túnel encerrado.' }
    Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
} else { Write-Host 'Nenhum supervisor registrado.' }

try {
    $orphanSsh = Get-CimInstance Win32_Process -Filter "Name = 'ssh.exe'" -ErrorAction Stop | Where-Object { $_.CommandLine -match "(?i)-D\s+127\.0\.0\.1:$port" }
    foreach ($item in $orphanSsh) { Stop-Process -Id $item.ProcessId -Force; Write-Host "ssh residual encerrado (PID $($item.ProcessId))." }
} catch {
    Write-Warning 'Não foi possível procurar processos ssh residuais neste contexto. Se necessário, encerre ssh.exe pelo Gerenciador de Tarefas.'
}
