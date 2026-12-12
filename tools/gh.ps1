# Invoke GitHub CLI with GH_TOKEN from repo-root .env (shell does not auto-load .env).
$ErrorActionPreference = 'Stop'
$wrapper = Join-Path $PSScriptRoot 'gh_with_env.py'
& python $wrapper @args
exit $LASTEXITCODE