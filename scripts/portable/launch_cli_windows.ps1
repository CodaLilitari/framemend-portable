# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
# FrameMend Portable command-line launcher.
[CmdletBinding(PositionalBinding = $false)]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$CliArguments
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0

$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\.."))
$python = Join-Path $root "python\python.exe"
$runtimeMarker = Join-Path $root "python\.framemend-portable-runtime.json"
$bootstrap = Join-Path $root "scripts\portable\bootstrap_windows.ps1"
$preflight = Join-Path $root "scripts\portable\preflight.py"

if (-not (Test-Path -LiteralPath (Join-Path $root "framemend\cli.py"))) {
    throw "Portable root is incomplete: framemend\cli.py was not found at $root"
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

$helpRequested = @(
    $CliArguments | Where-Object { $_ -in @("-h", "--help") }
).Count -gt 0
$versionRequested = @(
    $CliArguments | Where-Object { $_ -eq "--version" }
).Count -gt 0

if ($helpRequested -or $versionRequested) {
    # Help and version inspection must never bootstrap/download the runtime or
    # initialize CUDA. Use the private interpreter when it already exists;
    # otherwise provide enough bootstrap-free guidance to select a command.
    if (Test-Path -LiteralPath $python -PathType Leaf) {
        & $python -m framemend @CliArguments
        exit $LASTEXITCODE
    }
    if ($versionRequested) {
        Write-Host "FrameMend Portable 0.1.0-rc.12"
        exit 0
    }
    $requestedCommand = if ($CliArguments.Count -gt 0) {
        $CliArguments[0]
    } else {
        ""
    }
    Write-Host "FrameMend Portable command-line interface"
    switch ($requestedCommand) {
        "process" {
            Write-Host "usage: framemend process [options] INPUT [INPUT ...]"
            Write-Host "Process files/directories with watermark removal, NVIDIA cleanup, and/or upscaling."
        }
        "recover" {
            Write-Host "usage: framemend recover [MANIFEST] [--root DIR] [--dismiss] [terms flags]"
            Write-Host "List, resume, or dismiss an interrupted batch."
        }
        "doctor" {
            Write-Host "usage: framemend doctor"
            Write-Host "Inspect the local Windows/NVIDIA/FFmpeg setup."
        }
        "models" {
            Write-Host "usage: framemend models {status,install} ..."
            Write-Host "Inspect or install optional verified model packs."
        }
        "licenses" {
            Write-Host "usage: framemend licenses [--json]"
            Write-Host "Inspect the technical license/provenance inventory."
        }
        "web" {
            Write-Host "usage: framemend web [--open-browser]"
            Write-Host "Launch the local Web UI; browser opening is opt-in."
        }
        default {
            Write-Host "usage: framemend {process,recover,doctor,models,licenses,web} ..."
            Write-Host "Use COMMAND --help for command-specific help."
        }
    }
    Write-Host ""
    Write-Host "The private runtime is not installed. Help did not download it."
    Write-Host "Run a non-help command when ready to perform the first-run bootstrap."
    exit 0
}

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
    $rootMutex.Dispose()
    Write-Error "This FrameMend portable folder is already running or updating."
    exit 77
}

try {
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

    & $python -u -X faulthandler -m framemend @CliArguments
    $cliExitCode = $LASTEXITCODE
} finally {
    try { $rootMutex.ReleaseMutex() } catch {}
    $rootMutex.Dispose()
}
exit $cliExitCode
