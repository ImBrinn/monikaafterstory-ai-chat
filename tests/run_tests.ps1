# Runs the tests with MAS's own bundled Python 2.7 (read-only use: -B writes no bytecode).
param(
    [string]$MasDir = "C:\Games\Doki Doki Literature Club",
    [switch]$Live
)

$py = Join-Path $MasDir "lib\windows-i686\python.exe"
if (-not (Test-Path -LiteralPath $py)) { throw "MAS Python not found at $py. Pass -MasDir <your DDLC folder>." }

$env:PYTHONHOME = Join-Path $MasDir "lib\windows-i686"
$env:PYTHONPATH = (Join-Path $MasDir "lib\pythonlib2.7") + ";" + (Join-Path $MasDir "lib\windows-i686\Lib")
$env:AICHAT_MAS_DIR = $MasDir

# -O: MAS's stdlib ships as .pyo only.  -B: never write bytecode into the MAS folder.
& $py -O -B -s (Join-Path $PSScriptRoot "run_tests.py")
$code = $LASTEXITCODE
if ($Live -and $code -eq 0) {
    & $py -O -B -s (Join-Path $PSScriptRoot "live_check.py")
    $code = $LASTEXITCODE
}
exit $code
