[CmdletBinding()]
param(
    [Parameter()]
    [string]$OutputDirectory = "",

    [Parameter()]
    [switch]$IncludeModels,

    [Parameter()]
    [switch]$RequireCuda,

    [Parameter()]
    [switch]$ReuseStage,

    [Parameter()]
    [switch]$AllowDirty
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0

$sourceRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\..")).TrimEnd("\")
if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
    $OutputDirectory = Join-Path $sourceRoot "dist"
}
$outputRoot = [IO.Path]::GetFullPath($OutputDirectory).TrimEnd("\")
$outputPrefix = $outputRoot + "\"
$stageName = "SoraWatermarkCleaner-Windows-CUDA"
$stageRoot = [IO.Path]::GetFullPath((Join-Path $outputRoot $stageName))
$gitCommit = ""
$sourceDirty = $true
try {
    $gitCommit = (& git -C $sourceRoot rev-parse HEAD).Trim()
    $sourceDirty = @(& git -C $sourceRoot status --porcelain).Count -gt 0
} catch {
    $gitCommit = "unavailable"
}
if ($sourceDirty -and -not $AllowDirty) {
    throw (
        "Refusing to create a release artifact from a dirty or unversioned " +
        "source tree. Commit the intended source, or use -AllowDirty for a " +
        "development-only build."
    )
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

    $rootFiles = @(
        "gradio_app.py",
        "run.bat",
        "README.md",
        "README-ru.md",
        "README-uk.md",
        "README-de.md",
        "README-cho.md",
        "README-zh.md",
        "CHANGELOG.md",
        "LICENSE",
        "THIRD_PARTY_NOTICES.md",
        "requirements-portable-windows.in",
        "requirements-portable-windows.txt"
    )
    foreach ($relativePath in $rootFiles) {
        Copy-Item `
            -LiteralPath (Join-Path $sourceRoot $relativePath) `
            -Destination (Join-Path $stageRoot $relativePath) `
            -Force
    }

    $sorawmTarget = Join-Path $stageRoot "sorawm"
    New-Item -ItemType Directory -Path $sorawmTarget -Force | Out-Null
    foreach ($file in Get-ChildItem -LiteralPath (Join-Path $sourceRoot "sorawm") -File) {
        Copy-Item -LiteralPath $file.FullName -Destination $sorawmTarget -Force
    }
    foreach ($directoryName in @("cleaner", "models", "utils")) {
        Copy-Item `
            -LiteralPath (Join-Path $sourceRoot "sorawm\$directoryName") `
            -Destination $sorawmTarget `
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
    Copy-Item `
        -LiteralPath (Join-Path $sourceRoot "resources\watermark_template.png") `
        -Destination (Join-Path $stageRoot "resources\watermark_template.png") `
        -Force

    if ($IncludeModels -and -not $ReuseStage) {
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
    if ($IncludeModels -and $missingStageModels.Count -gt 0) {
        throw (
            "The staged portable build is missing requested models: " +
            ($missingStageModels -join ", ")
        )
    }
    $includesModels = $missingStageModels.Count -eq 0

    $buildManifest = [ordered]@{
        build_schema = 1
        built_utc = [DateTime]::UtcNow.ToString("o")
        source_commit = $gitCommit
        source_dirty = $sourceDirty
        includes_models = $includesModels
        runtime = Get-Content -LiteralPath (Join-Path $stageRoot "python\.sorawm-portable-runtime.json") -Raw | ConvertFrom-Json
    }
    $buildManifest |
        ConvertTo-Json -Depth 5 |
        Set-Content -LiteralPath (Join-Path $stageRoot "PORTABLE_BUILD.json") -Encoding UTF8

    $archivePath = Join-Path $outputRoot ($stageName + ".zip")
    if (Test-Path -LiteralPath $archivePath) {
        Remove-Item -LiteralPath $archivePath -Force
    }
    $archiveScript = Join-Path $stageRoot "scripts\portable\create_archive.py"
    $stagePython = Join-Path $stageRoot "python\python.exe"
    & $stagePython $archiveScript $stageRoot $archivePath
    if ($LASTEXITCODE -ne 0) {
        throw "ZIP64 archive creation failed with exit code $LASTEXITCODE"
    }

    $archiveHash = (Get-FileHash -LiteralPath $archivePath -Algorithm SHA256).Hash.ToLowerInvariant()
    $archiveLength = (Get-Item -LiteralPath $archivePath).Length
    $githubAssetLimit = 2GB
    $hashPath = $archivePath + ".sha256"
    "$archiveHash  $([IO.Path]::GetFileName($archivePath))" |
        Set-Content -LiteralPath $hashPath -Encoding ASCII

    Write-Host ""
    Write-Host "Portable Windows artifact is ready." -ForegroundColor Green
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
