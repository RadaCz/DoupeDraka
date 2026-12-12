# Local Chapter One play — starts API + Vite and opens the Mini App in your browser.
# Requires Python 3.11+ (.venv) and Node.js 20+.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
node "$PSScriptRoot\play-chapter-one-local.mjs"
exit $LASTEXITCODE