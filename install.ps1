param([string]$MasDir)

$ErrorActionPreference = "Stop"
$source = Join-Path $PSScriptRoot "game\Submods\Monika AI Chat"

function Test-MasDir([string]$dir) {
    return $dir -and (Test-Path -LiteralPath (Join-Path $dir "game\zz_submods.rpyc"))
}

if (-not (Test-MasDir $MasDir)) {
    $candidates = @(
        "${env:ProgramFiles(x86)}\Steam\steamapps\common\Doki Doki Literature Club",
        "$env:ProgramFiles\Steam\steamapps\common\Doki Doki Literature Club",
        "C:\Games\Doki Doki Literature Club",
        "$env:USERPROFILE\Desktop\Doki Doki Literature Club",
        "$env:USERPROFILE\Downloads\Doki Doki Literature Club"
    ) | Where-Object { Test-MasDir $_ }
    $MasDir = $candidates | Select-Object -First 1
}

if (-not (Test-MasDir $MasDir)) {
    Add-Type -AssemblyName System.Windows.Forms
    $picker = New-Object System.Windows.Forms.FolderBrowserDialog
    $picker.Description = "Select your Monika After Story folder (the one containing DDLC.exe)"
    if ($picker.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { Write-Host "Cancelled."; exit 1 }
    $MasDir = $picker.SelectedPath
    if (-not (Test-MasDir $MasDir)) { Write-Host "That folder doesn't look like a Monika After Story install."; exit 1 }
}

$target = Join-Path $MasDir "game\Submods\Monika AI Chat"
New-Item -ItemType Directory -Force -Path $target | Out-Null
Copy-Item -Path (Join-Path $source "*.rpy") -Destination $target -Force
Write-Host "Installed to $target"
Write-Host "Start the game, click Talk, then choose ""Let's chat""."
