# Sets up the page, the diary and the settings on this Windows computer.
# Run from this folder:  powershell -ExecutionPolicy Bypass -File setup.ps1
# It deletes nothing. If something is in the way, it stops before changing anything.
param(
  [string]$HomeDir = $env:USERPROFILE,
  [switch]$Force,  # replace a different page that is already there (the old one is kept as CLAUDE.md.old)
  [switch]$Save    # copy your live page back into page.md, with your user folder taken out
)
$ErrorActionPreference = 'Stop'
$utf8 = New-Object System.Text.UTF8Encoding $false

$claudeDir    = Join-Path $HomeDir '.claude'
$pagePath     = Join-Path $claudeDir 'CLAUDE.md'
$settingsPath = Join-Path $claudeDir 'settings.json'
$diaryDir     = Join-Path $HomeDir 'about-me'
$diaryPath    = Join-Path $diaryDir 'diary.md'
$homeSlash    = $HomeDir -replace '\\', '/'
$kitPage      = Join-Path $PSScriptRoot 'page.md'

# --- Save mode: live page -> page.md ---
if ($Save) {
  $generic = ([IO.File]::ReadAllText($pagePath) -replace "`r`n", "`n").Replace($homeSlash + '/about-me/diary.md', '~/about-me/diary.md')
  [IO.File]::WriteAllText($kitPage, $generic, $utf8)
  Write-Host 'Saved your live page into page.md, with your user folder taken out.'
  $user = Split-Path $HomeDir -Leaf
  if ($generic -match [regex]::Escape($homeSlash) -or $generic -match [regex]::Escape($HomeDir) -or $generic -match "\b$([regex]::Escape($user))\b") {
    Write-Host "Warning: page.md still mentions your user folder or the name '$user'. Remove it before sharing."
  }
  exit 0
}

# --- Check everything first ---

# The page, with the diary path fitted to this computer's user folder.
$page = [IO.File]::ReadAllText($kitPage) -replace "`r`n", "`n"   # same page whatever the line endings
$page = $page -replace '(~|[A-Za-z]:/Users/[^/`]+)/about-me/diary\.md', ($homeSlash + '/about-me/diary.md').Replace('$', '$$')

$writePage = $true
$keepOld = $false
if (Test-Path $pagePath) {
  if (([IO.File]::ReadAllText($pagePath) -replace "`r`n", "`n") -eq $page) { $writePage = $false }
  elseif ($Force) { $keepOld = $true }
  else {
    Write-Host "Stopped. A different page is already at $pagePath"
    Write-Host 'Nothing was changed. To replace it, run again with -Force at the end. Your old page will be kept as CLAUDE.md.old.'
    exit 1
  }
}

# The settings: keep everything already there, add only what is missing.
$settings = $null
if (Test-Path $settingsPath) {
  $raw = [IO.File]::ReadAllText($settingsPath)
  if ($raw.Trim()) {
    try { $settings = $raw | ConvertFrom-Json }
    catch {
      Write-Host "Stopped. $settingsPath is not valid JSON. Nothing was changed."
      exit 1
    }
  }
}
if ($null -eq $settings) { $settings = New-Object PSObject }

$writeSettings = $false
if ($settings.autoMemoryEnabled -ne $false) {
  $settings | Add-Member -NotePropertyName autoMemoryEnabled -NotePropertyValue $false -Force
  $writeSettings = $true
}
if ($null -eq $settings.permissions) {
  $settings | Add-Member -NotePropertyName permissions -NotePropertyValue (New-Object PSObject)
}
$rules = [ordered]@{ ask = 'Edit(~/.claude/CLAUDE.md)'; allow = 'Edit(~/about-me/diary.md)' }
foreach ($key in $rules.Keys) {
  $list = @($settings.permissions.$key | Where-Object { $_ })
  if ($list -notcontains $rules[$key]) {
    $settings.permissions | Add-Member -NotePropertyName $key -NotePropertyValue ($list + $rules[$key]) -Force
    $writeSettings = $true
  }
}

# --- Then write ---

New-Item -ItemType Directory -Force $claudeDir | Out-Null

if ($keepOld) { Copy-Item $pagePath "$pagePath.old" -Force; Write-Host "Old page: kept at $pagePath.old" }
if ($writePage) { [IO.File]::WriteAllText($pagePath, $page, $utf8); Write-Host "Page:     saved to $pagePath" }
else            { Write-Host 'Page:     already set up' }

if (Test-Path $diaryPath) { Write-Host 'Diary:    already there, left as it is' }
else {
  New-Item -ItemType Directory -Force $diaryDir | Out-Null
  $diary = "# Diary`n`nOne line per entry: date | what happened | my words | lesson`nKeep under 100 lines: merge repeats, delete what no longer fits.`n`n"
  [IO.File]::WriteAllText($diaryPath, $diary, $utf8)
  Write-Host "Diary:    created at $diaryPath"
}

if ($writeSettings) {
  [IO.File]::WriteAllText($settingsPath, ($settings | ConvertTo-Json -Depth 20), $utf8)
  Write-Host 'Settings: memory off, ask before page edits, diary allowed'
} else { Write-Host 'Settings: already set up' }

Write-Host 'Done. Start a new Claude Code chat to use it.'
