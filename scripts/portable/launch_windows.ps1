# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0

$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\.."))
$python = Join-Path $root "python\python.exe"
$runtimeMarker = Join-Path $root "python\.framemend-portable-runtime.json"
$bootstrap = Join-Path $root "scripts\portable\bootstrap_windows.ps1"
$preflight = Join-Path $root "scripts\portable\preflight.py"
$appEntry = Join-Path $root "scripts\portable\app_entry.py"
$updateChecker = Join-Path $root "scripts\portable\check_update_windows.ps1"
$updateRelaunchExitCode = 75
$updateRecoveryFailureExitCode = 76
$updateBusyExitCode = 77

$rootIdentitySha = [Security.Cryptography.SHA256]::Create()
try {
    $rootIdentityBytes = [Text.Encoding]::UTF8.GetBytes($root.ToLowerInvariant())
    $rootIdentity = ([BitConverter]::ToString(
        $rootIdentitySha.ComputeHash($rootIdentityBytes)
    )).Replace("-", "").Substring(0, 32)
} finally {
    $rootIdentitySha.Dispose()
}
$rootMutex = New-Object Threading.Mutex(
    $false,
    "Local\FrameMendPortable-$rootIdentity"
)
try {
    $rootMutexOwned = $rootMutex.WaitOne(0)
} catch [Threading.AbandonedMutexException] {
    $rootMutexOwned = $true
}
if (-not $rootMutexOwned) {
    Write-Error "This FrameMend portable folder is already running or updating."
    exit 77
}

if (-not (Test-Path -LiteralPath (Join-Path $root "gradio_app.py"))) {
    throw "Portable root is incomplete: gradio_app.py was not found at $root"
}

Set-Location -LiteralPath $root

$dataRoot = Join-Path $root "user_data"
$modelRoot = Join-Path $root "models"
$cacheRoot = Join-Path $dataRoot "cache"
$tempRoot = Join-Path $dataRoot "temp"

foreach ($directory in @(
    $dataRoot,
    $modelRoot,
    $cacheRoot,
    $tempRoot,
    (Join-Path $cacheRoot "torch"),
    (Join-Path $cacheRoot "huggingface"),
    (Join-Path $cacheRoot "ultralytics"),
    (Join-Path $cacheRoot "gradio"),
    (Join-Path $cacheRoot "matplotlib"),
    (Join-Path $cacheRoot "pycache"),
    (Join-Path $cacheRoot "nvidia\ComputeCache"),
    (Join-Path $cacheRoot "torchinductor"),
    (Join-Path $cacheRoot "triton")
)) {
    New-Item -ItemType Directory -Path $directory -Force | Out-Null
}

function Invoke-PortableUpdateChecker {
    param([Parameter()][switch]$RecoveryOnly)
    if (-not (Test-Path -LiteralPath (Join-Path $root "PORTABLE_BUILD.json") -PathType Leaf)) {
        return
    }
    if (-not (Test-Path -LiteralPath $updateChecker -PathType Leaf)) {
        Write-Error "Updater-aware portable metadata exists, but its safety checker is missing."
        exit $updateRecoveryFailureExitCode
    }
    $arguments = @(
        "-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", $updateChecker,
        "-Root", $root
    )
    if ($RecoveryOnly) { $arguments += "-RecoveryOnly" }
    & powershell.exe @arguments
    $updateExitCode = $LASTEXITCODE
    if ($updateExitCode -eq $updateRelaunchExitCode) {
        exit $updateRelaunchExitCode
    }
    if ($updateExitCode -eq $updateRecoveryFailureExitCode) {
        Write-Error (
            "An interrupted or invalid FrameMend installation could not be " +
            "made safe. Startup is blocked to avoid running mixed files."
        )
        exit $updateRecoveryFailureExitCode
    }
    if ($updateExitCode -eq $updateBusyExitCode) {
        Write-Error "This FrameMend portable folder is already active."
        exit $updateBusyExitCode
    }
    if ($updateExitCode -ne 0) {
        Write-Error (
            "The portable safety checker failed unexpectedly with exit code " +
            "$updateExitCode. Startup is blocked."
        )
        exit $updateRecoveryFailureExitCode
    }
}

# Update only a release-eligible portable extraction. Source checkouts and the
# developer-local FullOffline stage have no auto-update path. Recovery and the
# installed commit-marker check happen before bootstrap, so mixed application
# files are never executed. The network/validator phase runs after bootstrap.
Invoke-PortableUpdateChecker -RecoveryOnly

$env:FRAMEMEND_DATA_DIR = $dataRoot
$env:FRAMEMEND_MODEL_DIR = $modelRoot
$env:FRAMEMEND_GRADIO_HOST = if ($env:FRAMEMEND_GRADIO_HOST) {
    $env:FRAMEMEND_GRADIO_HOST
} else {
    "127.0.0.1"
}
$env:XDG_CACHE_HOME = $cacheRoot
$env:TORCH_HOME = Join-Path $cacheRoot "torch"
$env:HF_HOME = Join-Path $cacheRoot "huggingface"
$env:YOLO_CONFIG_DIR = Join-Path $cacheRoot "ultralytics"
$env:GRADIO_TEMP_DIR = Join-Path $cacheRoot "gradio"
$env:MPLCONFIGDIR = Join-Path $cacheRoot "matplotlib"
$env:PYTHONPYCACHEPREFIX = Join-Path $cacheRoot "pycache"
$env:CUDA_CACHE_PATH = Join-Path $cacheRoot "nvidia\ComputeCache"
$env:TORCHINDUCTOR_CACHE_DIR = Join-Path $cacheRoot "torchinductor"
$env:TRITON_CACHE_DIR = Join-Path $cacheRoot "triton"
$env:PYTHONNOUSERSITE = "1"
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:GRADIO_ANALYTICS_ENABLED = "False"
$env:HF_HUB_DISABLE_TELEMETRY = "1"
$env:DO_NOT_TRACK = "1"
$env:TEMP = $tempRoot
$env:TMP = $tempRoot
$env:PATH = (Join-Path $root "ffmpeg") + ";" + $env:PATH

if (
    -not (Test-Path -LiteralPath $python -PathType Leaf) -or
    -not (Test-Path -LiteralPath $runtimeMarker -PathType Leaf)
) {
    Write-Host ""
    Write-Host "Preparing the private Windows runtime (first launch only)..." -ForegroundColor Cyan
    & powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File $bootstrap -Root $root
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}

# A fresh starter ZIP has no private interpreter until bootstrap completes.
# Check for a newer immutable release now, before preflight, CUDA, or the app.
Invoke-PortableUpdateChecker

& $python $preflight --root $root --quick
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "The private runtime failed validation; rebuilding it safely..." -ForegroundColor Yellow
    & powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File $bootstrap -Root $root -Force
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
    & $python $preflight --root $root --quick
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}

Write-Host ""
Write-Host "Starting FrameMend Portable - Sora watermark remover..." -ForegroundColor Green
Write-Host "Closing this window stops the local app."
Write-Host "Persistent diagnostics: user_data\logs\runs" -ForegroundColor DarkGray
& $python -u -X faulthandler $appEntry
$appExitCode = $LASTEXITCODE
try { $rootMutex.ReleaseMutex() } catch {}
$rootMutex.Dispose()
exit $appExitCode
