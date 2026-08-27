param(
    [string]$EnvironmentName = "PythonPowerLab_build",
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $ProjectRoot
$BuildCache = Join-Path $ProjectRoot ".nuitka-cache"
New-Item -ItemType Directory -Force -Path $BuildCache | Out-Null
$env:NUITKA_CACHE_DIR = $BuildCache

if (-not $SkipTests) {
    Write-Host "Running Python Power Lab tests..." -ForegroundColor Cyan
    conda run -n $EnvironmentName python -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { throw "Tests failed; executable was not built." }
}

Write-Host "Building one-file Windows executable with Nuitka..." -ForegroundColor Cyan
conda run -n $EnvironmentName python -m nuitka main.py `
    --mode=onefile `
    --enable-plugin=pyside6 `
    --windows-console-mode=disable `
    --output-dir=dist `
    --output-filename=PythonPowerLab.exe `
    --product-name="Python Power Lab" `
    --file-description="Interactive Python learning academy" `
    --file-version=3.0.0.0 `
    --product-version=3.0.0.0 `
    --remove-output `
    --assume-yes-for-downloads

if ($LASTEXITCODE -ne 0) { throw "Nuitka build failed." }
Write-Host "Build complete: $ProjectRoot\dist\PythonPowerLab.exe" -ForegroundColor Green
