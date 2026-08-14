[CmdletBinding()]
param(
    [int]$ReconnectDelaySeconds = 5,
    [switch]$Once
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path $PSScriptRoot -Parent
$EnvFile = Join-Path $ProjectRoot '.env'
$LogDirectory = Join-Path $PSScriptRoot 'logs'
$StateDirectory = Join-Path $PSScriptRoot 'state'
$LogFile = Join-Path $LogDirectory 'ssh-tunnel.log'
$PidFile = Join-Path $StateDirectory 'tunnel-supervisor.pid'
New-Item -ItemType Directory -Force -Path $LogDirectory, $StateDirectory | Out-Null

function Write-Log([string]$Message) {
    $entry = "$(Get-Date -Format s) $Message"
    Add-Content -LiteralPath $LogFile -Value $entry
    Write-Host $entry
}

function Read-DotEnv([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { throw "Arquivo .env ausente: $Path" }
    $values = @{}
    foreach ($line in Get-Content -LiteralPath $Path) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith('#') -or -not $trimmed.Contains('=')) { continue }
        $name, $value = $trimmed.Split('=', 2)
        $values[$name.Trim()] = $value.Trim().Trim('"').Trim("'")
    }
    return $values
}

$mutex = New-Object System.Threading.Mutex($false, 'Local\BotEgressGatewaySshTunnel')
if (-not $mutex.WaitOne(0, $false)) { Write-Host 'O supervisor do túnel já está em execução.'; exit 0 }

try {
    $config = Read-DotEnv $EnvFile
    foreach ($key in 'ORACLE_SSH_HOST','ORACLE_SSH_USER','ORACLE_SSH_KEY_PATH') {
        if ([string]::IsNullOrWhiteSpace($config[$key])) { throw "$key precisa ser definido em .env" }
    }
    $hostName = $config['EGRESS_PROXY_HOST']; if (-not $hostName) { $hostName = '127.0.0.1' }
    $port = [int]($config['EGRESS_PROXY_PORT']); if (-not $port) { $port = 1080 }
    if ($hostName -ne '127.0.0.1' -and $hostName -ne 'localhost') { throw 'Por segurança, o SOCKS deve ficar em 127.0.0.1 ou localhost.' }
    if (-not (Test-Path -LiteralPath $config['ORACLE_SSH_KEY_PATH'])) { throw 'Chave SSH não encontrada (o caminho não é registrado no log).' }
    $ssh = Get-Command ssh.exe -ErrorAction Stop
    $existing = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($existing) { Write-Log "Porta 127.0.0.1:$port já está em uso; o túnel não será duplicado."; exit 0 }
    Set-Content -LiteralPath $PidFile -Value $PID
    $sshArgs = @('-N','-D',"127.0.0.1:$port",'-i',$config['ORACLE_SSH_KEY_PATH'], '-o','BatchMode=yes', '-o','ExitOnForwardFailure=yes', '-o','ServerAliveInterval=30', '-o','ServerAliveCountMax=3', '-o','ConnectTimeout=15', "$($config['ORACLE_SSH_USER'])@$($config['ORACLE_SSH_HOST'])")
    do {
        Write-Log "Iniciando SOCKS local em 127.0.0.1:$port."
        & $ssh.Source @sshArgs 2>&1 | ForEach-Object { Write-Log "ssh: $_" }
        $sshExitCode = $LASTEXITCODE
        Write-Log "ssh encerrou com código $sshExitCode. Reconexão em $ReconnectDelaySeconds s."
        if (-not $Once) { Start-Sleep -Seconds $ReconnectDelaySeconds }
    } while (-not $Once)
} catch {
    Write-Log "ERRO: $($_.Exception.Message)"
    exit 1
} finally {
    Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
    $mutex.ReleaseMutex() | Out-Null
    $mutex.Dispose()
}
