# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
[CmdletBinding()]
param(
    [Parameter()]
    [string]$OutputDirectory = "",

    [Parameter()]
    [switch]$FullOffline,

    [Parameter()]
    [switch]$RequireCuda,

    [Parameter()]
    [switch]$ReuseStage,

    [Parameter()]
    [switch]$AllowDirty
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0

if ($RequireCuda -and -not $FullOffline) {
    throw (
        "-RequireCuda applies only to a preassembled runtime. Use " +
        "-FullOffline -RequireCuda, or omit -RequireCuda for the default " +
        "first-run bootstrap package."
    )
}
if ($ReuseStage -and -not $FullOffline) {
    throw (
        "-ReuseStage applies only to -FullOffline builds. A starter build " +
        "must use a fresh allowlisted stage so no runtime, model, or user " +
        "files can leak into the archive."
    )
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

$sourceRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\..")).TrimEnd("\")
if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
    $OutputDirectory = Join-Path $sourceRoot "dist"
}
$outputRoot = [IO.Path]::GetFullPath($OutputDirectory).TrimEnd("\")
$outputPrefix = $outputRoot + "\"
$applicationVersion = "0.1.1"
$releaseTag = "windows-cuda-v0.1.1"
$updateChannel = "stable"
$updaterSchema = 2
$releaseStageName = "FM"
$releaseArchiveName = "FrameMend-Portable-Windows-CUDA-v0.1.1.zip"
$fullOfflineStageName = "FrameMend-Full-LOCAL"
$developmentStageName = "FrameMend-Dev-LOCAL"
$stageName = $(
    if ($FullOffline) {
        $fullOfflineStageName
    } elseif ($AllowDirty) {
        $developmentStageName
    } else {
        $releaseStageName
    }
)
$stageRoot = [IO.Path]::GetFullPath((Join-Path $outputRoot $stageName))
$stagePrefix = $stageRoot + "\"
$gitCommit = ""
$sourceDirty = $true
$buildUtc = [DateTime]::UtcNow.ToString(
    "o",
    [Globalization.CultureInfo]::InvariantCulture
)
$requiredUpdaterSources = @(
    "framemend\updater.py",
    "scripts\portable\check_update_windows.ps1",
    "scripts\portable\apply_update_windows.ps1",
    "scripts\portable\generate_update_metadata.py"
)
$missingUpdaterSources = @(
    $requiredUpdaterSources |
        Where-Object {
            -not (Test-Path -LiteralPath (Join-Path $sourceRoot $_) -PathType Leaf)
        }
)
if ($missingUpdaterSources.Count -gt 0) {
    throw (
        "Updater-aware v0.1.1 build is incomplete. Missing required source " +
        "files: " + ($missingUpdaterSources -join ", ")
    )
}
try {
    $gitCommitOutput = @(& git -C $sourceRoot rev-parse HEAD)
    if ($LASTEXITCODE -ne 0) {
        throw "git rev-parse failed."
    }
    $gitCommit = [string](($gitCommitOutput) -join "")
    $gitCommit = $gitCommit.Trim()
    if ($gitCommit -notmatch "^[0-9a-fA-F]{40}([0-9a-fA-F]{24})?$") {
        throw "git rev-parse returned an invalid commit identifier."
    }
    $gitStatusOutput = @(& git -C $sourceRoot status --porcelain)
    if ($LASTEXITCODE -ne 0) {
        throw "git status failed."
    }
    $sourceDirty = $gitStatusOutput.Count -gt 0
} catch {
    $gitCommit = "unavailable"
    $sourceDirty = $true
}
if ($sourceDirty -and -not $AllowDirty) {
    throw (
        "Refusing to create a release artifact from a dirty or unversioned " +
        "source tree. Commit the intended source, or use -AllowDirty for a " +
        "development-only build."
    )
}

# Clean release archives must be reproducible. Derive their embedded build
# timestamp from the committed source rather than the wall clock. Dirty/local
# development stages retain the actual build time because they are never
# eligible for publication.
if (
    (-not $FullOffline) -and
    (-not $AllowDirty) -and
    (-not $sourceDirty) -and
    $gitCommit -ne "unavailable"
) {
    $commitEpochText = [string]((
        & git -C $sourceRoot show -s --format=%ct $gitCommit
    ) -join "")
    $commitEpochText = $commitEpochText.Trim()
    if ($LASTEXITCODE -ne 0 -or $commitEpochText -notmatch "^\d+$") {
        throw "Could not derive the deterministic build timestamp from $gitCommit."
    }
    try {
        $commitEpoch = [Int64]::Parse(
            $commitEpochText,
            [Globalization.CultureInfo]::InvariantCulture
        )
        $buildUtc = [DateTimeOffset]::FromUnixTimeSeconds(
            $commitEpoch
        ).UtcDateTime.ToString(
            "o",
            [Globalization.CultureInfo]::InvariantCulture
        )
    } catch {
        throw (
            "Could not parse the deterministic build timestamp for " +
            ("{0}: {1}" -f $gitCommit, $commitEpochText)
        )
    }
}

if (-not $stageRoot.StartsWith(
    $outputPrefix,
    [StringComparison]::OrdinalIgnoreCase
)) {
    throw "Refusing to build outside the selected output directory."
}

New-Item -ItemType Directory -Path $outputRoot -Force | Out-Null
$stageUserData = Join-Path $stageRoot "user_data"
$userDataBackup = $null

try {
    if (Test-Path -LiteralPath $stageUserData -PathType Container) {
        $backupCandidate = Join-Path $outputRoot (
            ".portable-user-data-" + [Guid]::NewGuid().ToString("N")
        )
        Move-Item -LiteralPath $stageUserData -Destination $backupCandidate
        $userDataBackup = $backupCandidate
        Write-Host "Safeguarded existing portable user_data during the build."
    }

    if (-not $ReuseStage) {
        if (Test-Path -LiteralPath $stageRoot) {
            Remove-Item -LiteralPath $stageRoot -Recurse -Force
        }
        New-Item -ItemType Directory -Path $stageRoot -Force | Out-Null
    } elseif (-not (Test-Path -LiteralPath $stageRoot -PathType Container)) {
        throw "Cannot reuse a staging folder that does not exist: $stageRoot"
    }

    if ($ReuseStage) {
        # A reusable FullOffline stage keeps only its expensive private runtime
        # and model payloads. Recreate every application-owned source tree so
        # files deleted since the prior build cannot survive into the archive.
        foreach ($applicationTree in @(
            "docs",
            "licenses",
            "resources",
            "scripts",
            "framemend"
        )) {
            $applicationTreePath = Join-Path $stageRoot $applicationTree
            if (Test-Path -LiteralPath $applicationTreePath) {
                Remove-Item `
                    -LiteralPath $applicationTreePath `
                    -Recurse `
                    -Force
            }
        }
    }

    $rootFiles = @(
        "gradio_app.py",
        "run.bat",
        "framemend-cli.bat",
        "README.md",
        "README-ru.md",
        "README-uk.md",
        "README-de.md",
        "README-cho.md",
        "README-zh.md",
        "README-zh-Hant.md",
        "README-ja.md",
        "README-ko.md",
        "README-th.md",
        "README-es-419.md",
        "README-pt-BR.md",
        "README-fr.md",
        "README-vi.md",
        "one-click-portable.md",
        "CHANGELOG.md",
        "LICENSE",
        "LICENSE_SCOPE.md",
        "THIRD_PARTY_NOTICES.md",
        "THIRD_PARTY_COMPONENTS.json",
        "ASSET_PROVENANCE.json",
        "requirements-portable-windows.in",
        "requirements-portable-windows.txt"
    )
    foreach ($relativePath in $rootFiles) {
        Copy-Item `
            -LiteralPath (Join-Path $sourceRoot $relativePath) `
            -Destination (Join-Path $stageRoot $relativePath) `
            -Force
    }
    $documentationFiles = @(
        "docs\windows-user-guide.md",
        "docs\account-migration.md",
        "docs\windows-quick-start.md",
        "docs\cli-reference.md",
        "docs\developer-guide.md",
        "docs\validation\rc9-rtx-5070-ti.md",
        "docs\license-audit\windows-cuda-v0.1.0-rc.14.md",
        "docs\license-audit\windows-cuda-v0.1.0.md",
        "docs\license-audit\windows-cuda-v0.1.1.md",
        "docs\release-notes\windows-cuda-v0.1.0-rc.12.md",
        "docs\release-notes\windows-cuda-v0.1.0-rc.13.md",
        "docs\release-notes\windows-cuda-v0.1.0-rc.14.md",
        "docs\release-notes\windows-cuda-v0.1.0.md",
        "docs\release-notes\windows-cuda-v0.1.1.md"
    )
    $documentationTarget = Join-Path $stageRoot "docs"
    New-Item -ItemType Directory -Path $documentationTarget -Force | Out-Null
    foreach ($relativePath in $documentationFiles) {
        $destinationPath = Join-Path $stageRoot $relativePath
        $destinationParent = Split-Path -Parent $destinationPath
        New-Item -ItemType Directory -Path $destinationParent -Force |
            Out-Null
        Copy-Item `
            -LiteralPath (Join-Path $sourceRoot $relativePath) `
            -Destination $destinationPath `
            -Force
    }
    $screenshotDirectories = @("rc14")
    foreach ($screenshotDirectory in $screenshotDirectories) {
        $screenshotSource = Join-Path `
            $sourceRoot `
            "docs\images\$screenshotDirectory"
        if (Test-Path -LiteralPath $screenshotSource -PathType Container) {
            $screenshotTargetParent = Join-Path $stageRoot "docs\images"
            New-Item `
                -ItemType Directory `
                -Path $screenshotTargetParent `
                -Force |
                Out-Null
            Copy-Item `
                -LiteralPath $screenshotSource `
                -Destination $screenshotTargetParent `
                -Recurse `
                -Force
        }
    }
    $licenseSource = Join-Path $sourceRoot "licenses"
    if (-not (Test-Path -LiteralPath $licenseSource -PathType Container)) {
        throw "The required third-party license bundle is missing: $licenseSource"
    }
    Copy-Item `
        -LiteralPath $licenseSource `
        -Destination $stageRoot `
        -Recurse `
        -Force
    Copy-Item `
        -LiteralPath (Join-Path $sourceRoot "LICENSE") `
        -Destination (Join-Path $stageRoot "licenses\Apache-2.0.txt") `
        -Force

    $framemendTarget = Join-Path $stageRoot "framemend"
    New-Item -ItemType Directory -Path $framemendTarget -Force | Out-Null
    foreach ($file in Get-ChildItem -LiteralPath (Join-Path $sourceRoot "framemend") -File) {
        Copy-Item -LiteralPath $file.FullName -Destination $framemendTarget -Force
    }
    foreach ($directoryName in @("cleaner", "models", "utils")) {
        Copy-Item `
            -LiteralPath (Join-Path $sourceRoot "framemend\$directoryName") `
            -Destination $framemendTarget `
            -Recurse `
            -Force
    }

    New-Item -ItemType Directory -Path (Join-Path $stageRoot "scripts") -Force | Out-Null
    if ($ReuseStage) {
        $portableScriptsTarget = Join-Path $stageRoot "scripts\portable"
        New-Item -ItemType Directory -Path $portableScriptsTarget -Force | Out-Null
        Copy-Item `
            -Path (Join-Path $sourceRoot "scripts\portable\*") `
            -Destination $portableScriptsTarget `
            -Recurse `
            -Force
    } else {
        Copy-Item `
            -LiteralPath (Join-Path $sourceRoot "scripts\portable") `
            -Destination (Join-Path $stageRoot "scripts") `
            -Recurse
    }
    New-Item -ItemType Directory -Path (Join-Path $stageRoot "ffmpeg") -Force | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $stageRoot "models\checkpoint") -Force | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $stageRoot "resources") -Force | Out-Null

    # Source folders may contain ignored bytecode created by local tests. Keep
    # it out of both starter and full/offline artifacts: it can embed local
    # paths, is not portable across Python builds, and is never required.
    $stagedCacheDirectories = @(
        Get-ChildItem -LiteralPath $stageRoot -Directory -Recurse -Force |
            Where-Object { $_.Name -eq "__pycache__" }
    )
    foreach ($cacheDirectory in $stagedCacheDirectories) {
        $cachePath = [IO.Path]::GetFullPath($cacheDirectory.FullName)
        if (-not $cachePath.StartsWith(
            $stagePrefix,
            [StringComparison]::OrdinalIgnoreCase
        )) {
            throw "Refusing to remove a cache outside the portable stage: $cachePath"
        }
        Remove-Item -LiteralPath $cachePath -Recurse -Force
    }
    $stagedBytecodeFiles = @(
        Get-ChildItem -LiteralPath $stageRoot -File -Recurse -Force |
            Where-Object { $_.Extension -in @(".pyc", ".pyo") }
    )
    foreach ($bytecodeFile in $stagedBytecodeFiles) {
        $bytecodePath = [IO.Path]::GetFullPath($bytecodeFile.FullName)
        if (-not $bytecodePath.StartsWith(
            $stagePrefix,
            [StringComparison]::OrdinalIgnoreCase
        )) {
            throw "Refusing to remove bytecode outside the portable stage: $bytecodePath"
        }
        Remove-Item -LiteralPath $bytecodePath -Force
    }

    if ($FullOffline -and -not $ReuseStage) {
        $modelCopies = @{
            (Join-Path $sourceRoot "resources\best.pt") = (Join-Path $stageRoot "models\best.pt")
            (Join-Path $sourceRoot "resources\big-lama.pt") = (Join-Path $stageRoot "models\big-lama.pt")
            (Join-Path $sourceRoot "resources\checkpoint\E2FGVI-HQ-CVPR22.pth") = (Join-Path $stageRoot "models\checkpoint\E2FGVI-HQ-CVPR22.pth")
        }
        foreach ($entry in $modelCopies.GetEnumerator()) {
            if (-not (Test-Path -LiteralPath $entry.Key -PathType Leaf)) {
                throw "Requested model is missing: $($entry.Key)"
            }
            Copy-Item -LiteralPath $entry.Key -Destination $entry.Value
        }
    }

    if ($FullOffline) {
        $bootstrap = Join-Path $stageRoot "scripts\portable\bootstrap_windows.ps1"
        $bootstrapArguments = @(
            "-NoLogo",
            "-NoProfile",
            "-ExecutionPolicy", "Bypass",
            "-File", $bootstrap,
            "-Root", $stageRoot
        )
        if ($RequireCuda) {
            $bootstrapArguments += "-RequireCuda"
        }
        & powershell.exe @bootstrapArguments
        if ($LASTEXITCODE -ne 0) {
            throw "Portable runtime bootstrap failed with exit code $LASTEXITCODE"
        }
    }

    if (Test-Path -LiteralPath $stageUserData) {
        Remove-Item -LiteralPath $stageUserData -Recurse -Force
    }

    $requiredStageModels = @(
        (Join-Path $stageRoot "models\best.pt"),
        (Join-Path $stageRoot "models\big-lama.pt"),
        (Join-Path $stageRoot "models\checkpoint\E2FGVI-HQ-CVPR22.pth")
    )
    $missingStageModels = @(
        $requiredStageModels |
            Where-Object { -not (Test-Path -LiteralPath $_ -PathType Leaf) }
    )
    if ($FullOffline -and $missingStageModels.Count -gt 0) {
        throw (
            "The staged full/offline build is missing required models: " +
            ($missingStageModels -join ", ")
        )
    }
    $includesModels = $missingStageModels.Count -eq 0
    $runtimeMetadata = $null
    if ($FullOffline) {
        $runtimeMetadata = (
            Get-Content `
                -LiteralPath (Join-Path $stageRoot "python\.framemend-portable-runtime.json") `
                -Raw |
                ConvertFrom-Json
        )
    }

    $buildManifest = [ordered]@{
        build_schema = 6
        built_utc = $buildUtc
        application_version = $applicationVersion
        release_tag = $releaseTag
        update_channel = $updateChannel
        updater_schema = $updaterSchema
        updater_aware = (-not $FullOffline) -and (-not $AllowDirty)
        update_repository = "CodaLilitari/framemend-portable"
        immutable_release_required = $true
        update_manifest = $(
            if ($FullOffline -or $AllowDirty) { $null } else { "UPDATE_MANIFEST.json" }
        )
        commit_marker_file = $(
            if ($FullOffline -or $AllowDirty) { $null } else { "launcher.dat" }
        )
        private_roots = @("user_data", "models", "python", "ffmpeg")
        launcher_files = @(
            "run.bat",
            "framemend-cli.bat",
            "scripts/portable/launch_windows.ps1",
            "scripts/portable/launch_cli_windows.ps1",
            "scripts/portable/check_update_windows.ps1",
            "scripts/portable/apply_update_windows.ps1",
            "launcher.dat"
        )
        source_commit = $gitCommit
        source_dirty = $sourceDirty
        package_flavor = $(
            if ($FullOffline) {
                "full_offline_local_stage"
            } elseif ($AllowDirty) {
                "starter_local_development_stage"
            } else {
                "starter"
            }
        )
        release_eligible = (
            (-not $FullOffline) -and (-not $AllowDirty) -and (-not $sourceDirty)
        )
        first_run_bootstrap = -not $FullOffline
        runtime_included = [bool]$FullOffline
        includes_models = $includesModels
        nvidia_vfx_included = $false
        component_manifest_sha256 = Get-Sha256Hex `
            -Path (Join-Path $stageRoot "THIRD_PARTY_COMPONENTS.json")
        asset_manifest_sha256 = Get-Sha256Hex `
            -Path (Join-Path $stageRoot "ASSET_PROVENANCE.json")
        runtime = $runtimeMetadata
    }
    $buildManifest |
        ConvertTo-Json -Depth 5 |
        Set-Content -LiteralPath (Join-Path $stageRoot "PORTABLE_BUILD.json") -Encoding UTF8

    if ($FullOffline) {
        @"
LOCAL DEVELOPMENT STAGE ONLY

This folder contains a preassembled private runtime and model files. FrameMend
does not create a FullOffline archive because the redistributable runtime SBOM,
FFmpeg corresponding-source fulfillment, Microsoft runtime redistribution
review, and model-license audit are incomplete.

Do not upload or publish this folder as a release asset.
"@ |
            Set-Content `
                -LiteralPath (Join-Path $stageRoot "FULL_OFFLINE_LOCAL_ONLY.txt") `
                -Encoding UTF8
        Write-Host ""
        Write-Host "FullOffline local stage is ready." -ForegroundColor Yellow
        Write-Host "Folder: $stageRoot"
        Write-Warning (
            "No ZIP or SHA-256 release asset was created. FullOffline is " +
            "developer-local only."
        )
        return
    }

    if ($AllowDirty) {
        @"
LOCAL DEVELOPMENT STAGE ONLY

This unpacked starter stage may contain uncommitted source changes. It is not
an updater payload and intentionally has no UPDATE_MANIFEST.json, launcher.dat,
ZIP, or SHA-256 release asset.

Do not upload, publish, or use this folder as an automatic update.
"@ |
            Set-Content `
                -LiteralPath (Join-Path $stageRoot "DEVELOPMENT_LOCAL_ONLY.txt") `
                -Encoding UTF8
        Write-Host ""
        Write-Host "Local development starter stage is ready." -ForegroundColor Yellow
        Write-Host "Folder: $stageRoot"
        Write-Warning (
            "No ZIP, SHA-256, UPDATE_MANIFEST.json, or launcher.dat was " +
            "created. Rebuild from a clean commit for any release asset."
        )
        return
    }

    $updateMetadataScript = Join-Path `
        $stageRoot `
        "scripts\portable\generate_update_metadata.py"
    $metadataPython = Join-Path $sourceRoot "python\python.exe"
    if (-not (Test-Path -LiteralPath $metadataPython -PathType Leaf)) {
        $systemPython = Get-Command python.exe -ErrorAction SilentlyContinue
        if ($null -eq $systemPython) {
            throw (
                "Python is required to generate the immutable v0.1.1 update " +
                "inventory. Install Python or build from a prepared source checkout."
            )
        }
        $metadataPython = $systemPython.Source
    }
    $metadataArguments = @(
        $updateMetadataScript,
        $stageRoot,
        "--application-version", $applicationVersion,
        "--release-tag", $releaseTag,
        "--source-commit", $gitCommit
    )
    & $metadataPython @metadataArguments
    if ($LASTEXITCODE -ne 0) {
        throw "Could not generate the immutable v0.1.1 update inventory."
    }

    $forbiddenStarterFiles = @(
        Get-ChildItem -LiteralPath $stageRoot -File -Recurse -Force |
            Where-Object {
                $_.Extension -in @(
                    ".bin",
                    ".ckpt",
                    ".dll",
                    ".dylib",
                    ".engine",
                    ".exe",
                    ".gguf",
                    ".lib",
                    ".onnx",
                    ".pb",
                    ".plan",
                    ".pt",
                    ".pth",
                    ".pyd",
                    ".safetensors",
                    ".so",
                    ".whl"
                ) -or
                $_.FullName.StartsWith(
                    (Join-Path $stageRoot "user_data") + "\",
                    [StringComparison]::OrdinalIgnoreCase
                ) -or
                $_.FullName.StartsWith(
                    (Join-Path $stageRoot "python") + "\",
                    [StringComparison]::OrdinalIgnoreCase
                )
            }
    )
    if ($forbiddenStarterFiles.Count -gt 0) {
        throw (
            "Starter stage contains private runtime/model files: " +
            (($forbiddenStarterFiles | ForEach-Object { $_.FullName }) -join ", ")
        )
    }

    $archivePath = Join-Path $outputRoot $releaseArchiveName
    if (Test-Path -LiteralPath $archivePath) {
        Remove-Item -LiteralPath $archivePath -Force
    }
    $archiveScript = Join-Path $stageRoot "scripts\portable\create_archive.py"
    $archivePython = Join-Path $sourceRoot "python\python.exe"
    if (-not (Test-Path -LiteralPath $archivePython -PathType Leaf)) {
        $systemPython = Get-Command python.exe -ErrorAction SilentlyContinue
        if ($null -eq $systemPython) {
            throw (
                "Python is required to run the validated starter archive " +
                "creator. Install Python or build from a prepared source checkout."
            )
        }
        $archivePython = $systemPython.Source
    }
    & $archivePython $archiveScript $stageRoot $archivePath
    if ($LASTEXITCODE -ne 0) {
        throw "Starter archive creation failed with exit code $LASTEXITCODE"
    }

    # Exercise the exact validator used by installed clients against the final
    # ZIP. This independently re-hashes, safely extracts, and revalidates every
    # managed file before a checksum asset can be emitted.
    $auditRoot = Join-Path `
        $outputRoot `
        (".framemend-update-audit-" + [Guid]::NewGuid().ToString("N"))
    $auditStage = Join-Path $auditRoot "payload"
    $auditReport = Join-Path $auditRoot "report.json"
    New-Item -ItemType Directory -Path $auditRoot | Out-Null
    try {
        & $archivePython -m framemend.updater inspect-archive `
            --archive $archivePath `
            --staging-dir $auditStage `
            --expected-version $applicationVersion `
            --expected-tag $releaseTag `
            --json-out $auditReport
        if ($LASTEXITCODE -ne 0) {
            throw (
                "Final starter ZIP failed the installed-client update " +
                "validator with exit code $LASTEXITCODE"
            )
        }
        $audit = Get-Content -LiteralPath $auditReport -Raw | ConvertFrom-Json
        if (
            [string]$audit.manifest.source_commit -cne $gitCommit -or
            [string]$audit.manifest.version -cne $applicationVersion -or
            [string]$audit.manifest.release_tag -cne $releaseTag
        ) {
            throw "Final update audit report disagrees with the clean source commit."
        }
    } finally {
        $resolvedAuditRoot = [IO.Path]::GetFullPath($auditRoot)
        $resolvedOutputRoot = [IO.Path]::GetFullPath($outputRoot).TrimEnd("\")
        if (
            $resolvedAuditRoot.StartsWith(
                $resolvedOutputRoot + "\",
                [StringComparison]::OrdinalIgnoreCase
            ) -and
            (Test-Path -LiteralPath $resolvedAuditRoot)
        ) {
            Remove-Item -LiteralPath $resolvedAuditRoot -Recurse -Force
        }
    }

    $archiveHash = Get-Sha256Hex -Path $archivePath
    $archiveLength = (Get-Item -LiteralPath $archivePath).Length
    $githubAssetLimit = 2GB
    $hashPath = $archivePath + ".sha256"
    "$archiveHash  $([IO.Path]::GetFileName($archivePath))" |
        Set-Content -LiteralPath $hashPath -Encoding ASCII

    Write-Host ""
    Write-Host "Portable Windows artifact is ready." -ForegroundColor Green
    Write-Host "Flavor: $($buildManifest.package_flavor)"
    Write-Host "Folder: $stageRoot"
    Write-Host "Archive: $archivePath"
    Write-Host "SHA-256: $archiveHash"
    if ($archiveLength -ge $githubAssetLimit) {
        Write-Warning (
            "The archive is $archiveLength bytes, above GitHub's 2 GiB per-asset " +
            "limit. Keep it local or use external/multipart distribution."
        )
    }
} finally {
    if ($null -ne $userDataBackup) {
        if (Test-Path -LiteralPath $stageUserData) {
            Remove-Item -LiteralPath $stageUserData -Recurse -Force
        }
        New-Item -ItemType Directory -Path $stageRoot -Force | Out-Null
        Move-Item -LiteralPath $userDataBackup -Destination $stageUserData
        Write-Host "Restored existing portable user_data after the build."
    }
}
