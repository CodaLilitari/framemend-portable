[CmdletBinding()]
param(
    [Parameter()]
    [string]$Root = "",

    [Parameter()]
    [switch]$Force,

    [Parameter()]
    [switch]$RequireCuda
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$runtimeSchema = 6
$pythonVersion = "3.12.10"
$pythonArchiveName = "python-3.12.10-embed-amd64.zip"
$pythonUrl = "https://www.python.org/ftp/python/3.12.10/$pythonArchiveName"
$pythonSha256 = "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3"

$pipVersion = "26.1.2"
$pipWheelName = "pip-26.1.2-py3-none-any.whl"
$pipUrl = "https://files.pythonhosted.org/packages/5d/95/6b5cb3461ea5673ba0995989746db58eb18b91b54dbf331e72f569540946/$pipWheelName"
$pipSha256 = "382ff9f685ee3bc25864f820aa50505825f10f5458ffff07e30a6d96e5715cab"

$setuptoolsVersion = "81.0.0"
$setuptoolsWheelName = "setuptools-81.0.0-py3-none-any.whl"
$setuptoolsUrl = (
    "https://files.pythonhosted.org/packages/e1/e3/" +
    "c164c88b2e5ce7b24d667b9bd83589cf4f3520d97cad01534cd3c4f55fdb/" +
    $setuptoolsWheelName
)
$setuptoolsSha256 = "fdd925d5c5d9f62e4b74b30d6dd7828ce236fd6ed998a08d81de62ce5a6310d6"

$torchVersion = "2.12.1"
$torchvisionVersion = "0.27.1"
$torchIndex = "https://download.pytorch.org/whl/cu132"
$ffmpegAssetName = "ffmpeg-N-125773-g7002e01c19-win64-gpl.zip"
$ffmpegUrl = (
    "https://github.com/BtbN/FFmpeg-Builds/releases/download/" +
    "autobuild-2026-07-26-13-28/$ffmpegAssetName"
)
$ffmpegSha256 = "7b4bba1c917d2eb6528726cd1c1c4002af6e0c5b5a68271ed703fe28f15626a7"
$ffmpegSize = 168740859
$appLocalRuntimeSpecs = [ordered]@{
    "msvcp140.dll" = @{
        size = 557728
        sha256 = "0f885b509a685d2bbfa652fed26b5fb31d88fbdab0a978c641d1c7b8aa460aa9"
    }
    "vcomp140.dll" = @{
        size = 193152
        sha256 = "55aba23cdcd6484fbb06f4155b8ca75adfce7a881f10afd0c49457165e677164"
    }
}

if ([string]::IsNullOrWhiteSpace($Root)) {
    $Root = Join-Path $PSScriptRoot "..\.."
}
$rootPath = [IO.Path]::GetFullPath($Root).TrimEnd("\")
$rootPrefix = $rootPath + "\"

function Assert-PathUnderRoot {
    param([Parameter(Mandatory = $true)][string]$Path)
    $fullPath = [IO.Path]::GetFullPath($Path)
    if (-not $fullPath.StartsWith(
        $script:rootPrefix,
        [StringComparison]::OrdinalIgnoreCase
    )) {
        throw "Refusing to modify a path outside the portable root: $fullPath"
    }
    return $fullPath
}

function Remove-PortableDirectory {
    param([Parameter(Mandatory = $true)][string]$Path)
    $safePath = Assert-PathUnderRoot -Path $Path
    if (Test-Path -LiteralPath $safePath) {
        Remove-Item -LiteralPath $safePath -Recurse -Force
    }
}

function Get-VerifiedDownload {
    param(
        [Parameter(Mandatory = $true)][string]$Uri,
        [Parameter(Mandatory = $true)][string]$Destination,
        [Parameter(Mandatory = $true)][string]$Sha256,
        [Parameter()][long]$ExpectedSize = 0
    )

    $destinationPath = Assert-PathUnderRoot -Path $Destination
    $expectedHash = $Sha256.ToLowerInvariant()
    if (Test-Path -LiteralPath $destinationPath -PathType Leaf) {
        $existing = Get-Item -LiteralPath $destinationPath
        $existingHash = (Get-FileHash -LiteralPath $destinationPath -Algorithm SHA256).Hash.ToLowerInvariant()
        if (
            $existingHash -eq $expectedHash -and
            ($ExpectedSize -eq 0 -or $existing.Length -eq $ExpectedSize)
        ) {
            Write-Host "Using verified cache: $($existing.Name)"
            return
        }
        Remove-Item -LiteralPath $destinationPath -Force
    }

    $partialPath = Assert-PathUnderRoot -Path ($destinationPath + ".part")
    if (Test-Path -LiteralPath $partialPath) {
        Remove-Item -LiteralPath $partialPath -Force
    }

    Write-Host "Downloading $([IO.Path]::GetFileName($destinationPath))..." -ForegroundColor Cyan
    try {
        Invoke-WebRequest -UseBasicParsing -Uri $Uri -OutFile $partialPath -Headers @{
            "User-Agent" = "SoraWatermarkCleaner-portable"
        }
        $download = Get-Item -LiteralPath $partialPath
        $downloadHash = (Get-FileHash -LiteralPath $partialPath -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($downloadHash -ne $expectedHash) {
            throw "SHA-256 mismatch for $($download.Name): $downloadHash"
        }
        if ($ExpectedSize -ne 0 -and $download.Length -ne $ExpectedSize) {
            throw "Size mismatch for $($download.Name): $($download.Length)"
        }
        Move-Item -LiteralPath $partialPath -Destination $destinationPath
    } catch {
        if (Test-Path -LiteralPath $partialPath) {
            Remove-Item -LiteralPath $partialPath -Force
        }
        throw
    }
}

function Invoke-Checked {
    param(
        [Parameter(Mandatory = $true)][string]$Executable,
        [Parameter(Mandatory = $true)][string[]]$Arguments,
        [Parameter(Mandatory = $true)][string]$FailureMessage
    )
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$FailureMessage (exit code $LASTEXITCODE)"
    }
}

function Set-EmbeddedPythonPath {
    param(
        [Parameter(Mandatory = $true)][string]$PythonDirectory,
        [Parameter()][switch]$IncludeApplicationRoot
    )

    $pathFile = Join-Path $PythonDirectory "python312._pth"
    $pathEntries = @(
        "python312.zip",
        ".",
        "Lib\site-packages"
    )
    if ($IncludeApplicationRoot) {
        $pathEntries += ".."
    }
    $pathEntries += "import site"
    $pathEntries | Set-Content -LiteralPath $pathFile -Encoding ASCII
}

function Install-AppLocalRuntime {
    param([Parameter(Mandatory = $true)][string]$PythonDirectory)

    $runtimeSource = Join-Path $PythonDirectory "Lib\site-packages\sklearn\.libs"
    foreach ($runtimeName in $script:appLocalRuntimeSpecs.Keys) {
        $spec = $script:appLocalRuntimeSpecs[$runtimeName]
        $sourcePath = Join-Path $runtimeSource $runtimeName
        if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) {
            throw "The pinned scikit-learn wheel did not contain $runtimeName."
        }
        $sourceFile = Get-Item -LiteralPath $sourcePath
        $sourceHash = (
            Get-FileHash -LiteralPath $sourcePath -Algorithm SHA256
        ).Hash.ToLowerInvariant()
        if (
            $sourceFile.Length -ne [long]$spec.size -or
            $sourceHash -ne [string]$spec.sha256
        ) {
            throw "The app-local Microsoft C++ runtime file failed verification: $runtimeName"
        }
        Copy-Item `
            -LiteralPath $sourcePath `
            -Destination (Join-Path $PythonDirectory $runtimeName) `
            -Force
    }
}

if (-not [Environment]::Is64BitOperatingSystem) {
    throw "The portable CUDA build requires 64-bit Windows."
}
if (-not (Test-Path -LiteralPath (Join-Path $rootPath "requirements-portable-windows.txt"))) {
    throw "requirements-portable-windows.txt is missing from $rootPath"
}

$dataRoot = Join-Path $rootPath "user_data"
$cacheRoot = Join-Path $dataRoot "cache"
$downloadRoot = Join-Path $cacheRoot "bootstrap"
$modelRoot = Join-Path $rootPath "models"
$tempRoot = Join-Path $dataRoot "temp"
$pythonRoot = Join-Path $rootPath "python"
$pythonInstalling = Join-Path $rootPath "python.installing"
$ffmpegRoot = Join-Path $rootPath "ffmpeg"
$ffmpegInstalling = Join-Path $rootPath "ffmpeg.installing"
$requirements = Join-Path $rootPath "requirements-portable-windows.txt"
$preflight = Join-Path $rootPath "scripts\portable\preflight.py"
$runtimeMarker = Join-Path $pythonRoot ".sorawm-portable-runtime.json"

foreach ($directory in @(
    $dataRoot,
    $cacheRoot,
    $downloadRoot,
    $modelRoot,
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

$env:SORAWM_DATA_DIR = $dataRoot
$env:SORAWM_MODEL_DIR = $modelRoot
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
$env:PIP_CACHE_DIR = Join-Path $cacheRoot "pip"

$requirementsSha256 = (Get-FileHash -LiteralPath $requirements -Algorithm SHA256).Hash.ToLowerInvariant()
$runtimeCurrent = $false
$ffmpegMetadataCurrent = $false
if (
    -not $Force -and
    (Test-Path -LiteralPath (Join-Path $pythonRoot "python.exe") -PathType Leaf) -and
    (Test-Path -LiteralPath $runtimeMarker -PathType Leaf)
) {
    try {
        $marker = Get-Content -LiteralPath $runtimeMarker -Raw | ConvertFrom-Json
        $runtimeCurrent = (
            $marker.runtime_schema -eq $runtimeSchema -and
            $marker.python -eq $pythonVersion -and
            $marker.torch -eq $torchVersion -and
            $marker.torchvision -eq $torchvisionVersion -and
            $marker.requirements_sha256 -eq $requirementsSha256
        )
        $ffmpegMetadataCurrent = (
            $marker.ffmpeg_asset -eq $ffmpegAssetName -and
            [string]$marker.ffmpeg_digest -eq ("sha256:" + $ffmpegSha256) -and
            [long]$marker.ffmpeg_asset_size -eq $ffmpegSize
        )
    } catch {
        $runtimeCurrent = $false
    }
}

if (
    -not $runtimeCurrent -and
    -not $Force -and
    (Test-Path -LiteralPath (Join-Path $pythonRoot "python.exe") -PathType Leaf)
) {
    # A prior first-run attempt may have finished package installation before a
    # later preflight step failed. Adopt it only after exact-version, dependency,
    # path, FFmpeg, and application-import validation.
    Set-EmbeddedPythonPath -PythonDirectory $pythonRoot
    $existingPython = Join-Path $pythonRoot "python.exe"
    Install-AppLocalRuntime -PythonDirectory $pythonRoot
    & $existingPython -m pip check
    $pipCheckPassed = $LASTEXITCODE -eq 0
    Set-EmbeddedPythonPath `
        -PythonDirectory $pythonRoot `
        -IncludeApplicationRoot
    & $existingPython $preflight --root $rootPath
    if ($pipCheckPassed -and $LASTEXITCODE -eq 0) {
        Write-Host "Adopting the fully validated existing private runtime." -ForegroundColor Green
        $runtimeCurrent = $true
    }
}

if (-not $runtimeCurrent) {
    $pythonArchive = Join-Path $downloadRoot $pythonArchiveName
    $pipWheel = Join-Path $downloadRoot $pipWheelName
    $setuptoolsWheel = Join-Path $downloadRoot $setuptoolsWheelName
    Get-VerifiedDownload -Uri $pythonUrl -Destination $pythonArchive -Sha256 $pythonSha256
    Get-VerifiedDownload -Uri $pipUrl -Destination $pipWheel -Sha256 $pipSha256
    Get-VerifiedDownload `
        -Uri $setuptoolsUrl `
        -Destination $setuptoolsWheel `
        -Sha256 $setuptoolsSha256

    Remove-PortableDirectory -Path $pythonInstalling
    New-Item -ItemType Directory -Path $pythonInstalling -Force | Out-Null
    Expand-Archive -LiteralPath $pythonArchive -DestinationPath $pythonInstalling -Force

    Set-EmbeddedPythonPath -PythonDirectory $pythonInstalling

    $sitePackages = Join-Path $pythonInstalling "Lib\site-packages"
    New-Item -ItemType Directory -Path $sitePackages -Force | Out-Null
    $installingPython = Join-Path $pythonInstalling "python.exe"
    Invoke-Checked -Executable $installingPython -Arguments @(
        "-m", "zipfile", "-e", $pipWheel, $sitePackages
    ) -FailureMessage "Could not bootstrap pip"
    Invoke-Checked -Executable $installingPython -Arguments @(
        "-m", "zipfile", "-e", $setuptoolsWheel, $sitePackages
    ) -FailureMessage "Could not bootstrap setuptools"

    Write-Host "Installing the hash-locked PyTorch CUDA 13.2 and application runtime..." -ForegroundColor Cyan
    Invoke-Checked -Executable $installingPython -Arguments @(
        "-m", "pip", "install",
        "--disable-pip-version-check",
        "--no-warn-script-location",
        "--no-cache-dir",
        "--only-binary=:all:",
        "--no-binary=antlr4-python3-runtime",
        "--no-build-isolation",
        "--require-hashes",
        "-r", $requirements
    ) -FailureMessage "Could not install the application runtime"
    Invoke-Checked -Executable $installingPython -Arguments @(
        "-m", "pip", "check"
    ) -FailureMessage "The private Python dependency set is inconsistent"
    Install-AppLocalRuntime -PythonDirectory $pythonInstalling
    Set-EmbeddedPythonPath `
        -PythonDirectory $pythonInstalling `
        -IncludeApplicationRoot

    if (Test-Path -LiteralPath $pythonRoot) {
        $backupName = "python.previous." + (Get-Date -Format "yyyyMMdd-HHmmss")
        $backupPath = Assert-PathUnderRoot -Path (Join-Path $rootPath $backupName)
        Write-Host "Preserving the previous private runtime at $backupName" -ForegroundColor Yellow
        Move-Item -LiteralPath $pythonRoot -Destination $backupPath
    }
    Move-Item -LiteralPath $pythonInstalling -Destination $pythonRoot
}

$installFfmpeg = (
    $Force -or
    -not (Test-Path -LiteralPath (Join-Path $ffmpegRoot "ffmpeg.exe") -PathType Leaf) -or
    -not (Test-Path -LiteralPath (Join-Path $ffmpegRoot "ffprobe.exe") -PathType Leaf) -or
    -not $runtimeCurrent -or
    -not $ffmpegMetadataCurrent
)

if ($installFfmpeg) {
    Write-Host "Installing the pinned, verified FFmpeg Windows build..." -ForegroundColor Cyan
    $ffmpegArchive = Join-Path $downloadRoot $ffmpegAssetName
    Get-VerifiedDownload `
        -Uri $ffmpegUrl `
        -Destination $ffmpegArchive `
        -Sha256 $ffmpegSha256 `
        -ExpectedSize $ffmpegSize

    Remove-PortableDirectory -Path $ffmpegInstalling
    New-Item -ItemType Directory -Path $ffmpegInstalling -Force | Out-Null
    $ffmpegExtracted = Join-Path $ffmpegInstalling "extracted"
    Expand-Archive -LiteralPath $ffmpegArchive -DestinationPath $ffmpegExtracted -Force
    $ffmpegExe = @(Get-ChildItem -LiteralPath $ffmpegExtracted -Filter "ffmpeg.exe" -File -Recurse)
    $ffprobeExe = @(Get-ChildItem -LiteralPath $ffmpegExtracted -Filter "ffprobe.exe" -File -Recurse)
    if ($ffmpegExe.Count -ne 1 -or $ffprobeExe.Count -ne 1) {
        throw "The FFmpeg archive did not contain one ffmpeg.exe and one ffprobe.exe."
    }
    Copy-Item -LiteralPath $ffmpegExe[0].FullName -Destination (Join-Path $ffmpegInstalling "ffmpeg.exe")
    Copy-Item -LiteralPath $ffprobeExe[0].FullName -Destination (Join-Path $ffmpegInstalling "ffprobe.exe")
    $licenseFiles = @(Get-ChildItem -LiteralPath $ffmpegExtracted -Filter "LICENSE.txt" -File -Recurse)
    if ($licenseFiles.Count -ne 1) {
        throw "The FFmpeg archive did not contain exactly one LICENSE.txt file."
    }
    Copy-Item -LiteralPath $licenseFiles[0].FullName -Destination (Join-Path $ffmpegInstalling "FFMPEG-LICENSE.txt")
    Remove-PortableDirectory -Path $ffmpegExtracted

    New-Item -ItemType Directory -Path $ffmpegRoot -Force | Out-Null
    foreach ($runtimeName in @(
        "ffmpeg.exe",
        "ffprobe.exe",
        "FFMPEG-LICENSE.txt"
    )) {
        $existingRuntime = Assert-PathUnderRoot -Path (
            Join-Path $ffmpegRoot $runtimeName
        )
        if (Test-Path -LiteralPath $existingRuntime -PathType Leaf) {
            Remove-Item -LiteralPath $existingRuntime -Force
        }
        Move-Item `
            -LiteralPath (Join-Path $ffmpegInstalling $runtimeName) `
            -Destination $existingRuntime
    }
    Remove-PortableDirectory -Path $ffmpegInstalling
}

$env:PATH = $ffmpegRoot + ";" + $env:PATH
$finalPython = Join-Path $pythonRoot "python.exe"
Set-EmbeddedPythonPath `
    -PythonDirectory $pythonRoot `
    -IncludeApplicationRoot
$preflightArguments = @($preflight, "--root", $rootPath)
if ($RequireCuda) {
    $preflightArguments += "--require-cuda"
}
Invoke-Checked -Executable $finalPython -Arguments $preflightArguments -FailureMessage "Portable runtime preflight failed"

$newMarker = [ordered]@{
    runtime_schema = $runtimeSchema
    created_utc = [DateTime]::UtcNow.ToString("o")
    python = $pythonVersion
    python_archive_sha256 = $pythonSha256
    pip = $pipVersion
    pip_wheel_sha256 = $pipSha256
    setuptools = $setuptoolsVersion
    setuptools_wheel_sha256 = $setuptoolsSha256
    torch = $torchVersion
    torchvision = $torchvisionVersion
    torch_index = $torchIndex
    requirements_sha256 = $requirementsSha256
    ffmpeg_asset = $ffmpegAssetName
    ffmpeg_asset_size = $ffmpegSize
    ffmpeg_digest = "sha256:$ffmpegSha256"
    app_local_msvcp140_sha256 = $appLocalRuntimeSpecs["msvcp140.dll"].sha256
}
$newMarker | ConvertTo-Json | Set-Content -LiteralPath $runtimeMarker -Encoding UTF8

Write-Host ""
Write-Host "Portable runtime is ready." -ForegroundColor Green
Write-Host "Runtime: $pythonRoot"
Write-Host "FFmpeg: $ffmpegRoot"
Write-Host "Models and user data remain inside: $rootPath"
exit 0
