$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location (Join-Path $repoRoot 'frontend')
npm.cmd run build
