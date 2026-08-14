$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path $PSScriptRoot -Parent
$envPath = Join-Path $ProjectRoot '.env'
if (-not (Test-Path -LiteralPath $envPath)) { throw '.env ausente.' }
$values = @{}
Get-Content -LiteralPath $envPath | ForEach-Object { if ($_ -match '^\s*([^#=]+?)\s*=\s*(.*?)\s*$') { $values[$matches[1].Trim()] = $matches[2].Trim().Trim('"').Trim("'") } }
$port = if ($values['EGRESS_PROXY_PORT']) { [int]$values['EGRESS_PROXY_PORT'] } else { 1080 }
$listener = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $port -State Listen -ErrorAction SilentlyContinue
if (-not $listener) { throw "SOCKS em 127.0.0.1:$port não está escutando." }
Write-Host "SOCKS ativo em 127.0.0.1:$port. Validando IP pelo proxy..."
$old = $env:PYTHONPATH; $env:PYTHONPATH = (Join-Path $ProjectRoot 'python')
try { python -c "from egress_proxy import verificar_saida; verificar_saida()" } finally { $env:PYTHONPATH = $old }
