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

$runtimeSchema = 9
$runtimeStaleExitCode = 10
$pythonVersion = "3.13.15"
$pythonArchiveName = "python-3.13.15-embed-amd64.zip"
$pythonUrl = "https://www.python.org/ftp/python/3.13.15/$pythonArchiveName"
$pythonSha256 = "d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf"

$pipVersion = "26.2.1"
$pipWheelName = "pip-26.2.1-py3-none-any.whl"
$pipUrl = "https://files.pythonhosted.org/packages/f3/6e/1736e5b4ae2b778ef2f81c47d797de9f891d4d8acb047a24ca37a60294dd/$pipWheelName"
$pipSha256 = "71138adf1f4ca900cdb7d289c21b7494329f2332b6d85f0e1c42108c0384ed3e"
$pipSize = 1816632

$ffmpegAssetName = "ffmpeg-n8.1.2-34-g9b6c8969e0-win64-gpl-8.1.zip"
$ffmpegUrl = (
    "https://github.com/BtbN/FFmpeg-Builds/releases/download/" +
    "autobuild-2026-07-31-14-10/$ffmpegAssetName"
)
$ffmpegSha256 = "cc4156d51387566ea8ba653fc3a04897bdf812fddf652428d9030bbf7ae24835"
$ffmpegSize = 167405723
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

function Assert-PortableRootPathBudget {
    param([Parameter(Mandatory = $true)][string]$Path)

    # Measured from the complete Windows Python 3.13 / torch 2.13.0+cu130
    # staged inventory on 2026-08-20.  Keep the transaction and immediate
    # rollback names the same length as the final "python" directory so a safe
    # final tree is also safe while staged or retained for rollback.  The
    # eight-character reserve protects classic Win32 callers even when the
    # machine-wide long-path policy is disabled.
    $stageDirectoryName = ".fm-py"
    $rollbackDirectoryName = ".fmold"
    $finalDirectoryName = "python"
    $longestPackagedRelativePath = (
        "python\Lib\site-packages\torch-2.13.0+cu130.dist-info\licenses\" +
        "third_party\kineto\libkineto\third_party\dynolog\third_party\" +
        "prometheus-cpp\3rdparty\civetweb\src\third_party\" +
        "duktape-1.5.2\LICENSE.txt"
    )
    $classicMaximumFilePathChars = 259
    $safetyMarginChars = 8
    $stageRelativePath = (
        $stageDirectoryName +
        $longestPackagedRelativePath.Substring($finalDirectoryName.Length)
    )
    $rollbackRelativePath = (
        $rollbackDirectoryName +
        $longestPackagedRelativePath.Substring($finalDirectoryName.Length)
    )
    if (
        $stageRelativePath.Length -ne $longestPackagedRelativePath.Length -or
        $rollbackRelativePath.Length -ne $longestPackagedRelativePath.Length
    ) {
        throw "The portable Python path-budget invariant is invalid."
    }

    $maximumRootChars = (
        $classicMaximumFilePathChars -
        1 -
        $longestPackagedRelativePath.Length -
        $safetyMarginChars
    )
    $fullPath = [IO.Path]::GetFullPath($Path).TrimEnd("\")
    if ($fullPath.Length -gt $maximumRootChars) {
        throw (
            "The FrameMend portable folder path is too long for the pinned " +
            "Windows CUDA runtime when Windows long paths are disabled " +
            "($($fullPath.Length) characters; maximum $maximumRootChars). " +
            "Extract or move the complete FrameMend folder directly under a " +
            "drive root, for example C:\FrameMend-Portable-Windows-CUDA, " +
            "then rerun setup. FrameMend will not change system-wide Windows " +
            "long-path settings automatically."
        )
    }
}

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

function Test-CommittedRuntimeMarker {
    param([Parameter(Mandatory = $true)][string]$PythonDirectory)

    $safeDirectory = Assert-PathUnderRoot -Path $PythonDirectory
    if (-not (Test-Path -LiteralPath $safeDirectory -PathType Container)) {
        return $false
    }
    $markerPath = Assert-PathUnderRoot -Path (
        Join-Path $safeDirectory ".framemend-portable-runtime.json"
    )
    if (-not (Test-Path -LiteralPath $markerPath -PathType Leaf)) {
        return $false
    }
    $markerFile = Get-Item -LiteralPath $markerPath -Force
    if (
        ($markerFile.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0 -or
        $markerFile.Length -le 0 -or
        $markerFile.Length -gt 64KB
    ) {
        return $false
    }
    try {
        $marker = Get-Content -LiteralPath $markerPath -Raw | ConvertFrom-Json
        if ([int]$marker.runtime_schema -lt 1) { return $false }
        [void][DateTimeOffset]::Parse([string]$marker.created_utc)
        if ([string]$marker.python -notmatch "^[0-9]+\.[0-9]+\.[0-9]+$") {
            return $false
        }
        if ([string]$marker.requirements_sha256 -cnotmatch "^[0-9a-f]{64}$") {
            return $false
        }
    } catch {
        return $false
    }
    return $true
}

function Restore-InterruptedPreviousRuntime {
    param(
        [Parameter(Mandatory = $true)][string]$CurrentPath,
        [Parameter(Mandatory = $true)][string]$PreviousPath
    )

    $safeCurrent = Assert-PathUnderRoot -Path $CurrentPath
    $safePrevious = Assert-PathUnderRoot -Path $PreviousPath
    $expectedCurrent = [IO.Path]::GetFullPath(
        (Join-Path $script:rootPath "python")
    )
    $expectedPrevious = [IO.Path]::GetFullPath(
        (Join-Path $script:rootPath ".fmold")
    )
    if (
        -not $safeCurrent.Equals(
            $expectedCurrent,
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        -not $safePrevious.Equals(
            $expectedPrevious,
            [StringComparison]::OrdinalIgnoreCase
        )
    ) {
        throw "Interrupted runtime recovery is restricted to FrameMend paths."
    }
    if (-not (Test-Path -LiteralPath $safePrevious)) { return $false }
    if (-not (Test-Path -LiteralPath $safePrevious -PathType Container)) {
        throw "The immediate previous-runtime rollback path is not a directory."
    }
    if (Test-CommittedRuntimeMarker -PythonDirectory $safeCurrent) {
        # A stale-but-committed runtime is a normal dependency-upgrade source,
        # not an interrupted promotion. Keep it current until rotation; the
        # older rollback tree is not trusted or removed during this recovery
        # check because the known-current tree is still authoritative.
        return $false
    }
    if (-not (Test-CommittedRuntimeMarker -PythonDirectory $safePrevious)) {
        throw "The immediate previous-runtime rollback marker is not valid."
    }
    if (Test-Path -LiteralPath $safeCurrent) {
        # Promotion happened but its atomic marker commit did not. The verified
        # immediate previous generation is the only trusted rollback source.
        Remove-PortableDirectory -Path $safeCurrent
    }
    Write-Host "Restoring the immediate previous runtime after an interrupted setup." -ForegroundColor Yellow
    Move-Item -LiteralPath $safePrevious -Destination $safeCurrent
    return $true
}

function Preserve-ImmediatePreviousRuntime {
    param(
        [Parameter(Mandatory = $true)][string]$CurrentPath,
        [Parameter(Mandatory = $true)][string]$PreviousPath
    )

    $safeCurrent = Assert-PathUnderRoot -Path $CurrentPath
    $safePrevious = Assert-PathUnderRoot -Path $PreviousPath
    $expectedCurrent = [IO.Path]::GetFullPath(
        (Join-Path $script:rootPath "python")
    )
    $expectedPrevious = [IO.Path]::GetFullPath(
        (Join-Path $script:rootPath ".fmold")
    )
    if (
        -not $safeCurrent.Equals(
            $expectedCurrent,
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        -not $safePrevious.Equals(
            $expectedPrevious,
            [StringComparison]::OrdinalIgnoreCase
        )
    ) {
        throw "Previous-runtime rotation is restricted to FrameMend paths."
    }
    if (-not (Test-Path -LiteralPath $safeCurrent -PathType Container)) {
        throw "The current private Python runtime is not a directory."
    }
    if (-not (Test-CommittedRuntimeMarker -PythonDirectory $safeCurrent)) {
        if (Test-Path -LiteralPath $safePrevious) {
            throw (
                "Refusing to replace a previous rollback runtime with an " +
                "uncommitted current runtime."
            )
        }
        # A failed first installation can leave an uncommitted promoted tree
        # with no predecessor. The new stage has already passed installation
        # checks, so discard only that uncommitted tree rather than retaining it
        # as rollback material.
        Remove-PortableDirectory -Path $safeCurrent
        return
    }
    if (Test-Path -LiteralPath $safePrevious) {
        # Remove an older generation while the known-current runtime is still
        # untouched. A removal failure therefore aborts safely before rotation.
        Remove-PortableDirectory -Path $safePrevious
    }
    Write-Host "Preserving one immediate previous runtime at .fmold" -ForegroundColor Yellow
    Move-Item -LiteralPath $safeCurrent -Destination $safePrevious
    return $safePrevious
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

    $pathFile = Join-Path $PythonDirectory "python313._pth"
    $pathEntries = @("python313.zip", ".")
    if ($IncludeApplicationRoot) {
        $pathEntries += ".."
    }
    $pathEntries += "Lib\site-packages"
    $pathEntries += "import site"
    $pathEntries | Set-Content -LiteralPath $pathFile -Encoding ASCII
}

function Preserve-GradioHashSeed {
    param(
        [Parameter(Mandatory = $true)][string]$ExistingPythonDirectory,
        [Parameter(Mandatory = $true)][string]$StagedPythonDirectory
    )

    $sourcePath = Assert-PathUnderRoot -Path (
        Join-Path `
            $ExistingPythonDirectory `
            "Lib\site-packages\gradio\hash_seed.txt"
    )
    if (-not (Test-Path -LiteralPath $sourcePath -PathType Leaf)) {
        return $false
    }

    $destinationPath = Assert-PathUnderRoot -Path (
        Join-Path `
            $StagedPythonDirectory `
            "Lib\site-packages\gradio\hash_seed.txt"
    )
    $destinationDirectory = Assert-PathUnderRoot -Path (
        [IO.Path]::GetDirectoryName($destinationPath)
    )
    if (-not (Test-Path -LiteralPath $destinationDirectory -PathType Container)) {
        throw "The staged Gradio package is missing its package directory."
    }

    $source = Get-Item -LiteralPath $sourcePath -Force
    if (
        ($source.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0 -or
        $source.Length -ne 32
    ) {
        throw "The existing Gradio hash seed has an unsafe file identity."
    }
    $seed = [IO.File]::ReadAllText($sourcePath, [Text.Encoding]::ASCII)
    if ($seed -cnotmatch "^[0-9a-f]{32}$") {
        throw "The existing Gradio hash seed has an invalid format."
    }

    if (Test-Path -LiteralPath $destinationPath) {
        $destination = Get-Item -LiteralPath $destinationPath -Force
        if (
            $destination.PSIsContainer -or
            ($destination.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0
        ) {
            throw "The staged Gradio hash seed destination is unsafe."
        }
    }
    [IO.File]::WriteAllText(
        $destinationPath,
        $seed,
        [Text.UTF8Encoding]::new($false)
    )
    Write-Host "Preserved the existing Gradio recovery hash seed."
    return $true
}

function Find-ByteSequenceOffsets {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Data,
        [Parameter(Mandatory = $true)][byte[]]$Needle
    )

    if ($Needle.Length -eq 0) {
        throw "Cannot search for an empty launcher byte sequence."
    }
    $offset = 0
    while ($offset -le ($Data.Length - $Needle.Length)) {
        $candidate = [Array]::IndexOf(
            $Data,
            [byte]$Needle[0],
            $offset
        )
        if ($candidate -lt 0) { break }
        if ($candidate + $Needle.Length -gt $Data.Length) { break }
        $matches = $true
        for ($index = 1; $index -lt $Needle.Length; $index++) {
            if ($Data[$candidate + $index] -ne $Needle[$index]) {
                $matches = $false
                break
            }
        }
        if ($matches) {
            Write-Output $candidate
            $offset = $candidate + $Needle.Length
        } else {
            $offset = $candidate + 1
        }
    }
}

function Repair-StagedConsoleLaunchers {
    param(
        [Parameter(Mandatory = $true)][string]$StagedPythonDirectory,
        [Parameter(Mandatory = $true)][string]$FinalPythonDirectory
    )

    $safeStaged = Assert-PathUnderRoot -Path $StagedPythonDirectory
    $safeFinal = Assert-PathUnderRoot -Path $FinalPythonDirectory
    $expectedStaged = [IO.Path]::GetFullPath(
        (Join-Path $script:rootPath ".fm-py")
    )
    $expectedFinal = [IO.Path]::GetFullPath(
        (Join-Path $script:rootPath "python")
    )
    if (
        -not $safeStaged.Equals(
            $expectedStaged,
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        -not $safeFinal.Equals(
            $expectedFinal,
            [StringComparison]::OrdinalIgnoreCase
        )
    ) {
        throw "Console launcher repair is restricted to FrameMend runtime paths."
    }

    $scriptsDirectory = Assert-PathUnderRoot -Path (
        Join-Path $safeStaged "Scripts"
    )
    if (-not (Test-Path -LiteralPath $scriptsDirectory -PathType Container)) {
        throw "The staged Python Scripts directory is missing."
    }
    $stagedPython = Join-Path $safeStaged "python.exe"
    $finalPython = Join-Path $safeFinal "python.exe"
    $encoding = [Text.UTF8Encoding]::new($false, $true)
    $stagedPathBytes = $encoding.GetBytes($stagedPython)
    $finalPathBytes = $encoding.GetBytes($finalPython)
    if ($stagedPathBytes.Length -ne $finalPathBytes.Length) {
        throw "Staged and final launcher interpreter paths must be equal length."
    }
    $stagedSignature = $encoding.GetBytes("#!$stagedPython`nPK")
    $finalSignature = $encoding.GetBytes("#!$finalPython`nPK")
    if ($stagedSignature.Length -ne $finalSignature.Length) {
        throw "Staged and final launcher signatures must be equal length."
    }

    $repairedCount = 0
    foreach ($launcher in @(
        Get-ChildItem -LiteralPath $scriptsDirectory -Filter "*.exe" -File
    )) {
        $safeLauncher = Assert-PathUnderRoot -Path $launcher.FullName
        $launcherItem = Get-Item -LiteralPath $safeLauncher -Force
        if (
            $launcherItem.PSIsContainer -or
            ($launcherItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0
        ) {
            throw "Refusing an unsafe staged console launcher: $safeLauncher"
        }
        $bytes = [IO.File]::ReadAllBytes($safeLauncher)
        $pathOffsets = @(
            Find-ByteSequenceOffsets -Data $bytes -Needle $stagedPathBytes
        )
        $signatureOffsets = @(
            Find-ByteSequenceOffsets -Data $bytes -Needle $stagedSignature
        )
        if ($pathOffsets.Count -eq 0 -and $signatureOffsets.Count -eq 0) {
            continue
        }
        if ($pathOffsets.Count -ne 1 -or $signatureOffsets.Count -ne 1) {
            throw (
                "Staged console launcher does not have one exact shebang/archive " +
                "binding: $safeLauncher"
            )
        }
        [Array]::Copy(
            $finalSignature,
            0,
            $bytes,
            [int]$signatureOffsets[0],
            $finalSignature.Length
        )
        if (@(
            Find-ByteSequenceOffsets -Data $bytes -Needle $stagedPathBytes
        ).Count -ne 0) {
            throw "Staged interpreter bytes remain in launcher: $safeLauncher"
        }
        if (
            @(
                Find-ByteSequenceOffsets -Data $bytes -Needle $finalSignature
            ).Count -ne 1 -or
            @(
                Find-ByteSequenceOffsets -Data $bytes -Needle $finalPathBytes
            ).Count -ne 1
        ) {
            throw "Rebound console launcher failed validation: $safeLauncher"
        }
        [IO.File]::WriteAllBytes($safeLauncher, $bytes)
        $repairedCount++
    }
    if ($repairedCount -lt 1) {
        throw "No generated staged console launchers were safely rebound."
    }
    Write-Host "Rebound $repairedCount generated console launchers."
    return $repairedCount
}

function Get-RuntimeContractStatus {
    param([Parameter(Mandatory = $true)][string]$RequirementsSha256)

    $pythonExecutable = Join-Path $script:pythonRoot "python.exe"
    $markerPath = Join-Path $script:pythonRoot ".framemend-portable-runtime.json"
    $pathFile = Join-Path $script:pythonRoot "python313._pth"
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
        pip_wheel_size = $script:pipSize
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
        "python313.zip",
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
$pythonInstalling = Join-Path $rootPath ".fm-py"
$pythonBackupRoot = Join-Path $rootPath ".fmold"
$legacyPythonInstalling = Join-Path $rootPath ".framemend-python.installing"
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
    $pythonBackupRoot,
    $legacyPythonInstalling,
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

[void](Assert-PortableRootPathBudget -Path $rootPath)
[void](Restore-InterruptedPreviousRuntime `
    -CurrentPath $pythonRoot `
    -PreviousPath $pythonBackupRoot)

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
    $preflightPassed = $LASTEXITCODE -eq 0
    $existingLauncherPassed = $false
    $existingGradioLauncher = Join-Path $pythonRoot "Scripts\gradio.exe"
    if (Test-Path -LiteralPath $existingGradioLauncher -PathType Leaf) {
        try {
            & $existingGradioLauncher --help *> $null
            $existingLauncherPassed = $LASTEXITCODE -eq 0
        } catch {
            $existingLauncherPassed = $false
        }
    }
    if ($pipCheckPassed -and $preflightPassed -and $existingLauncherPassed) {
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
    Get-VerifiedDownload `
        -Uri $pipUrl `
        -Destination $pipWheel `
        -Sha256 $pipSha256 `
        -ExpectedSize $pipSize

    Remove-PortableDirectory -Path $legacyPythonInstalling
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

    Write-Host "Installing the hash-locked PyTorch CUDA 13.0 and application runtime..." -ForegroundColor Cyan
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
    [void](Preserve-GradioHashSeed `
        -ExistingPythonDirectory $pythonRoot `
        -StagedPythonDirectory $pythonInstalling)
    Install-AppLocalRuntime -PythonDirectory $pythonInstalling
    Set-EmbeddedPythonPath `
        -PythonDirectory $pythonInstalling `
        -IncludeApplicationRoot
    [void](Repair-StagedConsoleLaunchers `
        -StagedPythonDirectory $pythonInstalling `
        -FinalPythonDirectory $pythonRoot)

    if (Test-Path -LiteralPath $pythonRoot) {
        $pythonBackupPath = Preserve-ImmediatePreviousRuntime `
            -CurrentPath $pythonRoot `
            -PreviousPath $pythonBackupRoot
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
Invoke-Checked `
    -Executable (Join-Path $pythonRoot "Scripts\gradio.exe") `
    -Arguments @("--help") `
    -FailureMessage "The rebound Gradio console launcher failed validation"

$newMarker = [ordered]@{
    runtime_schema = $runtimeSchema
    created_utc = [DateTime]::UtcNow.ToString("o")
    python = $pythonVersion
    python_archive = $pythonArchiveName
    python_archive_sha256 = $pythonSha256
    pip = $pipVersion
    pip_wheel = $pipWheelName
    pip_wheel_size = $pipSize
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
