# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
[CmdletBinding()]
param(
    [Parameter()]
    [string]$Root = "",

    [Parameter()]
    [switch]$Force,

    [Parameter()]
    [switch]$RequireCuda,

    [Parameter()]
    [switch]$CheckCurrent
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$runtimeSchema = 8
$runtimeStaleExitCode = 10
$pythonVersion = "3.12.10"
$pythonArchiveName = "python-3.12.10-embed-amd64.zip"
$pythonUrl = "https://www.python.org/ftp/python/3.12.10/$pythonArchiveName"
$pythonSha256 = "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3"

$pipVersion = "26.1.2"
$pipWheelName = "pip-26.1.2-py3-none-any.whl"
$pipUrl = "https://files.pythonhosted.org/packages/5d/95/6b5cb3461ea5673ba0995989746db58eb18b91b54dbf331e72f569540946/$pipWheelName"
$pipSha256 = "382ff9f685ee3bc25864f820aa50505825f10f5458ffff07e30a6d96e5715cab"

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

    $current = $fullPath
    while ($true) {
        $item = Get-Item `
            -LiteralPath $current `
            -Force `
            -ErrorAction SilentlyContinue
        if (
            $null -ne $item -and
            ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0
        ) {
            throw (
                "Refusing portable runtime path through a link or reparse " +
                "point: $current"
            )
        }
        if ($current -ieq $script:rootPath) { break }
        $parent = [IO.Path]::GetDirectoryName($current)
        if ([string]::IsNullOrWhiteSpace($parent) -or $parent -eq $current) {
            throw "Could not validate portable runtime path ancestry: $fullPath"
        }
        $current = $parent.TrimEnd("\")
    }
    return $fullPath
}

function Get-Sha256Hex {
    param([Parameter(Mandatory = $true)][string]$Path)
    $stream = [IO.File]::Open(
        $Path,
        [IO.FileMode]::Open,
        [IO.FileAccess]::Read,
        [IO.FileShare]::Read
    )
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString(
            $sha.ComputeHash($stream)
        )).Replace("-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
        $stream.Dispose()
    }
}

function Remove-PortableDirectory {
    param([Parameter(Mandatory = $true)][string]$Path)
    $safePath = Assert-PathUnderRoot -Path $Path
    if (Test-Path -LiteralPath $safePath) {
        $rootItem = Get-Item -LiteralPath $safePath -Force
        if (-not $rootItem.PSIsContainer) {
            throw "Refusing to recursively remove a non-directory path: $safePath"
        }
        $pending = [Collections.Generic.Stack[string]]::new()
        $pending.Push($safePath)
        while ($pending.Count -gt 0) {
            $directory = $pending.Pop()
            foreach ($child in @(
                Get-ChildItem -LiteralPath $directory -Force -ErrorAction Stop
            )) {
                if (
                    ($child.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0
                ) {
                    throw (
                        "Refusing to remove a portable staging tree containing " +
                        "a link or reparse point: $($child.FullName)"
                    )
                }
                if ($child.PSIsContainer) {
                    $pending.Push($child.FullName)
                }
            }
        }
        Remove-Item -LiteralPath $safePath -Recurse -Force
    }
}

function Restore-PromotedPortableDirectory {
    param(
        [Parameter(Mandatory = $true)][string]$CurrentPath,
        [Parameter()][AllowEmptyString()][string]$BackupPath = "",
        [Parameter(Mandatory = $true)][string]$Label
    )

    $safeCurrent = Assert-PathUnderRoot -Path $CurrentPath
    $safeBackup = $null
    if (-not [string]::IsNullOrWhiteSpace($BackupPath)) {
        $safeBackup = Assert-PathUnderRoot -Path $BackupPath
    }
    if (
        $null -ne $safeBackup -and
        -not (Test-Path -LiteralPath $safeBackup -PathType Container)
    ) {
        throw "$Label rollback backup is missing: $safeBackup"
    }
    if (Test-Path -LiteralPath $safeCurrent) {
        Remove-PortableDirectory -Path $safeCurrent
    }
    if ($null -ne $safeBackup) {
        Move-Item -LiteralPath $safeBackup -Destination $safeCurrent
    }
}

function Restore-PromotedRuntimeSet {
    param(
        [Parameter(Mandatory = $true)][bool]$PythonPromoted,
        [Parameter(Mandatory = $true)][string]$PythonPath,
        [Parameter()][AllowEmptyString()][string]$PythonBackupPath = "",
        [Parameter(Mandatory = $true)][bool]$FfmpegPromoted,
        [Parameter(Mandatory = $true)][string]$FfmpegPath,
        [Parameter()][AllowEmptyString()][string]$FfmpegBackupPath = ""
    )

    $rollbackErrors = New-Object 'Collections.Generic.List[string]'
    if ($FfmpegPromoted) {
        try {
            Restore-PromotedPortableDirectory `
                -CurrentPath $FfmpegPath `
                -BackupPath $FfmpegBackupPath `
                -Label "FFmpeg runtime"
        } catch {
            $rollbackErrors.Add("FFmpeg runtime: $($_.Exception.Message)")
        }
    }
    if ($PythonPromoted) {
        try {
            Restore-PromotedPortableDirectory `
                -CurrentPath $PythonPath `
                -BackupPath $PythonBackupPath `
                -Label "Private Python runtime"
        } catch {
            $rollbackErrors.Add("Private Python runtime: $($_.Exception.Message)")
        }
    }
    if ($rollbackErrors.Count -gt 0) {
        throw ($rollbackErrors -join " | ")
    }
}

function Write-RuntimeMarkerAtomically {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)]$Marker
    )

    $safePath = Assert-PathUnderRoot -Path $Path
    $temporary = Assert-PathUnderRoot -Path (
        $safePath + ".tmp." + [Guid]::NewGuid().ToString("N")
    )
    $replaceBackup = Assert-PathUnderRoot -Path (
        $safePath + ".replace-backup"
    )
    try {
        $Marker |
            ConvertTo-Json |
            Set-Content -LiteralPath $temporary -Encoding UTF8
        if (Test-Path -LiteralPath $safePath -PathType Leaf) {
            [IO.File]::Replace($temporary, $safePath, $replaceBackup, $true)
            Remove-Item `
                -LiteralPath $replaceBackup `
                -Force `
                -ErrorAction SilentlyContinue
        } else {
            [IO.File]::Move($temporary, $safePath)
        }
    } finally {
        if (Test-Path -LiteralPath $temporary) {
            Remove-Item `
                -LiteralPath $temporary `
                -Force `
                -ErrorAction SilentlyContinue
        }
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
        $existingHash = Get-Sha256Hex -Path $destinationPath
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
            "User-Agent" = "FrameMend-Portable"
        }
        $download = Get-Item -LiteralPath $partialPath
        $downloadHash = Get-Sha256Hex -Path $partialPath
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

function Get-LockedRequirementVersion {
    param(
        [Parameter(Mandatory = $true)][string]$LockPath,
        [Parameter(Mandatory = $true)][string]$Distribution
    )

    $pattern = "^$([Regex]::Escape($Distribution))==([^\\\s]+)"
    $versions = @(
        Get-Content -LiteralPath $LockPath | ForEach-Object {
            if ($_ -match $pattern) { $Matches[1] }
        }
    )
    if ($versions.Count -ne 1) {
        throw (
            "The portable dependency lock must pin exactly one " +
            "$Distribution version."
        )
    }
    return [string]$versions[0]
}

function Get-LockedTorchIndex {
    param([Parameter(Mandatory = $true)][string]$LockPath)

    $pattern = (
        "^--(?:extra-)?index-url\s+" +
        "(https://download\.pytorch\.org/whl/cu[0-9]+)\s*$"
    )
    $indexes = @(
        Get-Content -LiteralPath $LockPath | ForEach-Object {
            if ($_ -match $pattern) { $Matches[1] }
        } | Select-Object -Unique
    )
    if ($indexes.Count -ne 1) {
        throw "The portable dependency lock must declare one CUDA PyTorch index."
    }
    return [string]$indexes[0]
}

function Set-EmbeddedPythonPath {
    param(
        [Parameter(Mandatory = $true)][string]$PythonDirectory,
        [Parameter()][switch]$IncludeApplicationRoot
    )

    $pathFile = Join-Path $PythonDirectory "python312._pth"
    $pathEntries = @("python312.zip", ".")
    if ($IncludeApplicationRoot) {
        $pathEntries += ".."
    }
    $pathEntries += "Lib\site-packages"
    $pathEntries += "import site"
    $pathEntries | Set-Content -LiteralPath $pathFile -Encoding ASCII
}

function Get-RuntimeContractStatus {
    param([Parameter(Mandatory = $true)][string]$RequirementsSha256)

    $pythonExecutable = Join-Path $script:pythonRoot "python.exe"
    $markerPath = Join-Path $script:pythonRoot ".framemend-portable-runtime.json"
    $pathFile = Join-Path $script:pythonRoot "python312._pth"
    foreach ($requiredFile in @(
        $pythonExecutable,
        $markerPath,
        $pathFile,
        (Join-Path $script:ffmpegRoot "ffmpeg.exe"),
        (Join-Path $script:ffmpegRoot "ffprobe.exe"),
        (Join-Path $script:ffmpegRoot "FFMPEG-LICENSE.txt")
    )) {
        if (-not (Test-Path -LiteralPath $requiredFile -PathType Leaf)) {
            return [pscustomobject]@{
                Current = $false
                Reason = "required runtime file is missing: $requiredFile"
            }
        }
    }

    try {
        $marker = Get-Content -LiteralPath $markerPath -Raw | ConvertFrom-Json
    } catch {
        return [pscustomobject]@{
            Current = $false
            Reason = "the private runtime marker is unreadable"
        }
    }

    $expected = [ordered]@{
        runtime_schema = $script:runtimeSchema
        python = $script:pythonVersion
        python_archive = $script:pythonArchiveName
        python_archive_sha256 = $script:pythonSha256
        pip = $script:pipVersion
        pip_wheel = $script:pipWheelName
        pip_wheel_sha256 = $script:pipSha256
        torch = $script:torchVersion
        torchvision = $script:torchvisionVersion
        torch_index = $script:torchIndex
        requirements_sha256 = $RequirementsSha256
        ffmpeg_asset = $script:ffmpegAssetName
        ffmpeg_asset_size = $script:ffmpegSize
        ffmpeg_digest = "sha256:$($script:ffmpegSha256)"
        app_local_msvcp140_size = [long]$script:appLocalRuntimeSpecs["msvcp140.dll"].size
        app_local_msvcp140_sha256 = [string]$script:appLocalRuntimeSpecs["msvcp140.dll"].sha256
        app_local_vcomp140_size = [long]$script:appLocalRuntimeSpecs["vcomp140.dll"].size
        app_local_vcomp140_sha256 = [string]$script:appLocalRuntimeSpecs["vcomp140.dll"].sha256
    }
    $expectedKeys = @($expected.Keys) + @("created_utc")
    $actualKeys = @($marker.PSObject.Properties.Name)
    if (
        $actualKeys.Count -ne $expectedKeys.Count -or
        @(Compare-Object `
            -ReferenceObject @($expectedKeys | Sort-Object) `
            -DifferenceObject @($actualKeys | Sort-Object)).Count -ne 0
    ) {
        return [pscustomobject]@{
            Current = $false
            Reason = "the private runtime marker schema is older or unexpected"
        }
    }
    foreach ($key in $expected.Keys) {
        if ([string]$marker.$key -cne [string]$expected[$key]) {
            return [pscustomobject]@{
                Current = $false
                Reason = "the private runtime marker disagrees at $key"
            }
        }
    }
    try {
        [void][DateTimeOffset]::Parse([string]$marker.created_utc)
    } catch {
        return [pscustomobject]@{
            Current = $false
            Reason = "the private runtime marker has an invalid creation time"
        }
    }

    $expectedPathEntries = @(
        "python312.zip",
        ".",
        "..",
        "Lib\site-packages",
        "import site"
    )
    $actualPathEntries = @(Get-Content -LiteralPath $pathFile)
    if (
        $actualPathEntries.Count -ne $expectedPathEntries.Count -or
        (Compare-Object `
            -ReferenceObject $expectedPathEntries `
            -DifferenceObject $actualPathEntries `
            -SyncWindow 0)
    ) {
        return [pscustomobject]@{
            Current = $false
            Reason = "the embedded Python path order is stale"
        }
    }

    foreach ($runtimeName in $script:appLocalRuntimeSpecs.Keys) {
        $spec = $script:appLocalRuntimeSpecs[$runtimeName]
        $runtimePath = Join-Path $script:pythonRoot $runtimeName
        if (-not (Test-Path -LiteralPath $runtimePath -PathType Leaf)) {
            return [pscustomobject]@{
                Current = $false
                Reason = "the app-local runtime is missing $runtimeName"
            }
        }
        $runtimeFile = Get-Item -LiteralPath $runtimePath
        $runtimeHash = Get-Sha256Hex -Path $runtimePath
        if (
            $runtimeFile.Length -ne [long]$spec.size -or
            $runtimeHash -cne [string]$spec.sha256
        ) {
            return [pscustomobject]@{
                Current = $false
                Reason = "the app-local runtime identity is stale: $runtimeName"
            }
        }
    }

    return [pscustomobject]@{
        Current = $true
        Reason = "the private runtime contract is current"
    }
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
        $sourceHash = Get-Sha256Hex -Path $sourcePath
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
$pythonInstalling = Join-Path $rootPath ".framemend-python.installing"
$ffmpegRoot = Join-Path $rootPath "ffmpeg"
$ffmpegInstalling = Join-Path $rootPath ".framemend-ffmpeg.installing"
$requirements = Join-Path $rootPath "requirements-portable-windows.txt"
$preflight = Join-Path $rootPath "scripts\portable\preflight.py"
$runtimeMarker = Join-Path $pythonRoot ".framemend-portable-runtime.json"
foreach ($portablePath in @(
    $requirements,
    $dataRoot,
    $cacheRoot,
    $downloadRoot,
    $modelRoot,
    $tempRoot,
    $pythonRoot,
    $pythonInstalling,
    $ffmpegRoot,
    $ffmpegInstalling
)) {
    [void](Assert-PathUnderRoot -Path $portablePath)
}
$torchVersion = Get-LockedRequirementVersion `
    -LockPath $requirements `
    -Distribution "torch"
$torchvisionVersion = Get-LockedRequirementVersion `
    -LockPath $requirements `
    -Distribution "torchvision"
$torchIndex = Get-LockedTorchIndex -LockPath $requirements
$requirementsSha256 = Get-Sha256Hex -Path $requirements

if ($CheckCurrent) {
    $status = Get-RuntimeContractStatus -RequirementsSha256 $requirementsSha256
    Write-Host $status.Reason
    if ($status.Current) { exit 0 }
    exit $runtimeStaleExitCode
}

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
    $safeDirectory = Assert-PathUnderRoot -Path $directory
    New-Item -ItemType Directory -Path $safeDirectory -Force | Out-Null
}

$env:FRAMEMEND_DATA_DIR = $dataRoot
$env:FRAMEMEND_MODEL_DIR = $modelRoot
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

$runtimeStatus = Get-RuntimeContractStatus -RequirementsSha256 $requirementsSha256
$runtimeCurrent = (-not $Force) -and $runtimeStatus.Current
$ffmpegMetadataCurrent = $runtimeCurrent
$markerExistedBeforeBootstrap = Test-Path -LiteralPath $runtimeMarker -PathType Leaf

if (
    -not $runtimeCurrent -and
    -not $Force -and
    -not $markerExistedBeforeBootstrap -and
    (Test-Path -LiteralPath (Join-Path $pythonRoot "python.exe") -PathType Leaf)
) {
    # A prior first-run attempt may have finished package installation before a
    # later preflight step failed. Adopt it only after exact-version, dependency,
    # path, FFmpeg, and application-import validation.
    Set-EmbeddedPythonPath -PythonDirectory $pythonRoot
    $existingPython = Join-Path $pythonRoot "python.exe"
    Install-AppLocalRuntime -PythonDirectory $pythonRoot
    & $existingPython -m pip --isolated check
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

$pythonBackupPath = $null
$ffmpegBackupPath = $null
$pythonPromoted = $false
$ffmpegPromoted = $false
$runtimeCommitCompleted = $false
try {
if (-not $runtimeCurrent) {
    $pythonArchive = Join-Path $downloadRoot $pythonArchiveName
    $pipWheel = Join-Path $downloadRoot $pipWheelName
    Get-VerifiedDownload -Uri $pythonUrl -Destination $pythonArchive -Sha256 $pythonSha256
    Get-VerifiedDownload -Uri $pipUrl -Destination $pipWheel -Sha256 $pipSha256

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

    Write-Host "Installing the hash-locked PyTorch CUDA 13.2 and application runtime..." -ForegroundColor Cyan
    Invoke-Checked -Executable $installingPython -Arguments @(
        "-m", "pip", "--isolated", "install",
        "--disable-pip-version-check",
        "--no-warn-script-location",
        "--no-cache-dir",
        "--only-binary=:all:",
        "--require-hashes",
        "-r", $requirements
    ) -FailureMessage "Could not install the application runtime"
    Invoke-Checked -Executable $installingPython -Arguments @(
        "-m", "pip", "--isolated", "check"
    ) -FailureMessage "The private Python dependency set is inconsistent"
    Install-AppLocalRuntime -PythonDirectory $pythonInstalling
    Set-EmbeddedPythonPath `
        -PythonDirectory $pythonInstalling `
        -IncludeApplicationRoot

    if (Test-Path -LiteralPath $pythonRoot) {
        $backupName = (
            "python.previous." +
            (Get-Date -Format "yyyyMMdd-HHmmss-fff") +
            "-" + [Guid]::NewGuid().ToString("N").Substring(0, 8)
        )
        $pythonBackupPath = Assert-PathUnderRoot -Path (
            Join-Path $rootPath $backupName
        )
        Write-Host "Preserving the previous private runtime at $backupName" -ForegroundColor Yellow
        Move-Item -LiteralPath $pythonRoot -Destination $pythonBackupPath
    }
    try {
        Move-Item -LiteralPath $pythonInstalling -Destination $pythonRoot
        $pythonPromoted = $true
    } catch {
        $promotionError = $_
        if (
            $null -ne $pythonBackupPath -and
            -not (Test-Path -LiteralPath $pythonRoot) -and
            (Test-Path -LiteralPath $pythonBackupPath)
        ) {
            try {
                Move-Item -LiteralPath $pythonBackupPath -Destination $pythonRoot
            } catch {
                throw (
                    "Private runtime promotion and rollback both failed. " +
                    "The previous runtime remains at $pythonBackupPath. " +
                    "Promotion error: $promotionError; rollback error: $_"
                )
            }
        }
        throw "Private runtime promotion failed; the previous runtime was restored: $promotionError"
    }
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

    if (Test-Path -LiteralPath $ffmpegRoot) {
        $ffmpegBackupName = (
            "ffmpeg.previous." +
            (Get-Date -Format "yyyyMMdd-HHmmss-fff") +
            "-" + [Guid]::NewGuid().ToString("N").Substring(0, 8)
        )
        $ffmpegBackupPath = Assert-PathUnderRoot -Path (
            Join-Path $rootPath $ffmpegBackupName
        )
        Move-Item -LiteralPath $ffmpegRoot -Destination $ffmpegBackupPath
    }
    try {
        Move-Item -LiteralPath $ffmpegInstalling -Destination $ffmpegRoot
        $ffmpegPromoted = $true
    } catch {
        $promotionError = $_
        if (
            $null -ne $ffmpegBackupPath -and
            -not (Test-Path -LiteralPath $ffmpegRoot) -and
            (Test-Path -LiteralPath $ffmpegBackupPath)
        ) {
            try {
                Move-Item -LiteralPath $ffmpegBackupPath -Destination $ffmpegRoot
            } catch {
                throw (
                    "FFmpeg promotion and rollback both failed. The previous " +
                    "runtime remains at $ffmpegBackupPath. Promotion error: " +
                    "$promotionError; rollback error: $_"
                )
            }
        }
        throw "FFmpeg promotion failed; the previous runtime was restored: $promotionError"
    }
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
    python_archive = $pythonArchiveName
    python_archive_sha256 = $pythonSha256
    pip = $pipVersion
    pip_wheel = $pipWheelName
    pip_wheel_sha256 = $pipSha256
    torch = $torchVersion
    torchvision = $torchvisionVersion
    torch_index = $torchIndex
    requirements_sha256 = $requirementsSha256
    ffmpeg_asset = $ffmpegAssetName
    ffmpeg_asset_size = $ffmpegSize
    ffmpeg_digest = "sha256:$ffmpegSha256"
    app_local_msvcp140_size = [long]$appLocalRuntimeSpecs["msvcp140.dll"].size
    app_local_msvcp140_sha256 = $appLocalRuntimeSpecs["msvcp140.dll"].sha256
    app_local_vcomp140_size = [long]$appLocalRuntimeSpecs["vcomp140.dll"].size
    app_local_vcomp140_sha256 = $appLocalRuntimeSpecs["vcomp140.dll"].sha256
}
Write-RuntimeMarkerAtomically -Path $runtimeMarker -Marker $newMarker
$runtimeCommitCompleted = $true
} catch {
    $runtimeFailure = $_
    try {
        Restore-PromotedRuntimeSet `
            -PythonPromoted $pythonPromoted `
            -PythonPath $pythonRoot `
            -PythonBackupPath $(
                if ($null -eq $pythonBackupPath) { "" } else { $pythonBackupPath }
            ) `
            -FfmpegPromoted $ffmpegPromoted `
            -FfmpegPath $ffmpegRoot `
            -FfmpegBackupPath $(
                if ($null -eq $ffmpegBackupPath) { "" } else { $ffmpegBackupPath }
            )
    } catch {
        throw (
            "Portable runtime migration failed: " +
            $runtimeFailure.Exception.Message +
            ". Automatic runtime rollback also failed: " +
            $_.Exception.Message
        )
    }
    throw $runtimeFailure
}

if ($runtimeCommitCompleted -and $null -ne $ffmpegBackupPath) {
    try {
        Remove-PortableDirectory -Path $ffmpegBackupPath
    } catch {
        Write-Warning (
            "The previous FFmpeg backup could not be removed and remains " +
            "at ${ffmpegBackupPath}: $_"
        )
    }
}

Write-Host ""
Write-Host "Portable runtime is ready." -ForegroundColor Green
Write-Host "Runtime: $pythonRoot"
Write-Host "FFmpeg: $ffmpegRoot"
Write-Host "Models and user data remain inside: $rootPath"
exit 0
