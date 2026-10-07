$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$front = Join-Path $root "webapp\frontend"
if (-not (Test-Path (Join-Path $front "package.json"))) { exit 0 }
$bun = Join-Path $env:USERPROFILE ".bun\bin\bun.exe"
if (-not (Test-Path $bun)) { $bun = "bun" }
Push-Location $front
& $bun x @biomejs/biome check src/
$code = $LASTEXITCODE
Pop-Location
exit $code
