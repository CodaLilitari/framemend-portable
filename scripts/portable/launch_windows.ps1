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
exit $LASTEXITCODE
