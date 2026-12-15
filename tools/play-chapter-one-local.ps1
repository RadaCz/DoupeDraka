# Local Chapter One play — starts API + Vite and opens the Mini App in your browser.
# Requires Python 3.12 (.venv) and Node.js 24.24.0 (npm 11.21.3).
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$projectNode = Join-Path $PSScriptRoot '..\.local-node\node-v24.24.0-win-x64\node.exe'
$node = if (Test-Path -LiteralPath $projectNode) { (Resolve-Path -LiteralPath $projectNode).Path } else { 'node' }
& $node "$PSScriptRoot\play-chapter-one-local.mjs"
exit $LASTEXITCODE
