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

# Nuitka 4.1.3's Zig default targets the build machine's CPU. Explicitly
# target baseline x64 for BOTH the application and the one-file launcher.
# Replace inherited optimization flags so -march=native cannot override this.
$SavedCompilerFlags = @{}
foreach ($FlagName in @("CFLAGS", "CCFLAGS", "CXXFLAGS", "LDFLAGS")) {
    $SavedCompilerFlags[$FlagName] = [Environment]::GetEnvironmentVariable($FlagName, "Process")
    [Environment]::SetEnvironmentVariable($FlagName, $null, "Process")
}
$env:CCFLAGS = "-march=x86_64"
$env:LDFLAGS = "-march=x86_64"

try {
Write-Host "Building baseline x64 one-file Windows executable with Nuitka..." -ForegroundColor Cyan
conda run --no-capture-output -n $EnvironmentName python -m nuitka main.py `
    --zig `
    --mode=onefile `
    --enable-plugin=pyside6 `
    --windows-console-mode=disable `
    --output-dir=dist `
    --output-filename=PythonPowerLab.exe `
    --product-name="Python Power Lab" `
    --file-description="Interactive Python learning academy" `
    --file-version=3.0.2.0 `
    --product-version=3.0.2.0 `
    --report=.nuitka-cache/compat-build-report.xml `
    --remove-output `
    --assume-yes-for-downloads

if ($LASTEXITCODE -ne 0) { throw "Nuitka build failed." }
}
finally {
    foreach ($FlagName in $SavedCompilerFlags.Keys) {
        [Environment]::SetEnvironmentVariable($FlagName, $SavedCompilerFlags[$FlagName], "Process")
    }
}
Write-Host "Build complete: $ProjectRoot\dist\PythonPowerLab.exe" -ForegroundColor Green
