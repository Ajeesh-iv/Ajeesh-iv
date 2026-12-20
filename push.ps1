param(
    [string]$Message = "",
    [switch]$RefreshCards
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

Write-Host "Pulling latest updates from origin/main..." -ForegroundColor Cyan
git pull --rebase --autostash origin main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($RefreshCards) {
    Write-Host "Refreshing live GitHub stats & animated SVGs..." -ForegroundColor Cyan
    python ".github/scripts/generate_cards.py"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

if ([string]::IsNullOrWhiteSpace($Message)) {
    $stamp = Get-Date -Format "yyyy-MM-dd HH:mm"
    $Message = "chore: update interactive profile ($stamp)"
}

git add -A
$status = git status --porcelain
if ([string]::IsNullOrWhiteSpace($status)) {
    Write-Host "Pushing local commits to origin/main..." -ForegroundColor Green
    git push origin main
    exit $LASTEXITCODE
}

Write-Host "Committing changes..." -ForegroundColor Cyan
git commit -m $Message
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Syncing before push..." -ForegroundColor Cyan
git pull --rebase -X theirs origin main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Pushing to GitHub (Ajeesh-iv/Ajeesh-iv)..." -ForegroundColor Green
git push origin main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Done! Live profile updated: https://github.com/Ajeesh-iv" -ForegroundColor Green
