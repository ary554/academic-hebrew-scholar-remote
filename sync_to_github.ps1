<#
.SYNOPSIS
    Syncs all cross-platform skills from the local Antigravity plugin to the GitHub Remote Agents repository,
    while preserving cloud-only files (AGENTS.md, README.md, .gitignore, .github/).
#>
param(
    [string]$Message = "Sync updated skills from local academic-hebrew-scholar plugin",
    [switch]$NoPush
)

$ErrorActionPreference = "Stop"
$localSkills = "C:\Users\mgold\.gemini\config\plugins\academic-hebrew-scholar\skills"
$repoRoot    = "C:\Users\mgold\.gemini\antigravity\scratch\academic-hebrew-scholar-remote"
$repoSkills  = Join-Path $repoRoot ".agents\skills"
$git         = "C:\Program Files\Git\cmd\git.exe"

if (-not (Test-Path $localSkills)) { throw "Local plugin skills not found: $localSkills" }
if (-not (Test-Path $repoRoot))    { throw "GitHub repo folder not found: $repoRoot" }

Write-Host "Syncing skills from local plugin to GitHub repo (preserving cloud AGENTS.md & CI)..." -ForegroundColor Cyan

# Clean and mirror .agents/skills cleanly
if (Test-Path $repoSkills) {
    Remove-Item -Path $repoSkills -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $repoSkills | Out-Null
Copy-Item -Path (Join-Path $localSkills "*") -Destination $repoSkills -Recurse -Force

# Remove Python bytecode caches
Get-ChildItem -Path $repoSkills -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
    Remove-Item -Recurse -Force

# Normalize all .sh scripts to LF line endings for Linux
$shFiles = Get-ChildItem -Path $repoRoot -Recurse -File -Filter "*.sh"
foreach ($f in $shFiles) {
    $text = [System.IO.File]::ReadAllText($f.FullName) -replace "`r`n", "`n"
    [System.IO.File]::WriteAllText($f.FullName, $text, (New-Object System.Text.UTF8Encoding($false)))
}

Push-Location $repoRoot
try {
    & $git add -A
    foreach ($f in $shFiles) {
        $rel = $f.FullName.Substring($repoRoot.Length + 1).Replace("\", "/")
        & $git update-index --chmod=+x $rel
    }
    $status = & $git status --porcelain
    if (-not $status) {
        Write-Host "No changes to sync — GitHub repo is already up to date." -ForegroundColor Green
        return
    }
    & $git commit -m $Message
    if ($LASTEXITCODE -ne 0) { throw "git commit failed with exit code $LASTEXITCODE" }
    if (-not $NoPush) {
        & $git push origin main
        if ($LASTEXITCODE -ne 0) { throw "git push failed with exit code $LASTEXITCODE" }
        Write-Host "Synced and pushed successfully to GitHub!" -ForegroundColor Green
    } else {
        Write-Host "Committed locally (-NoPush specified)." -ForegroundColor Yellow
    }
} finally {
    Pop-Location
}
