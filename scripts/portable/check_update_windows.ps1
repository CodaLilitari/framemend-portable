# FrameMend Portable opt-in immutable-release checker.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Root,
    [Parameter()][switch]$RecoveryOnly
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$relaunchExitCode = 75
$recoveryFailureExitCode = 76
$busyExitCode = 77
$product = "framemend-portable"
$repository = "andreipemberton/framemend-portable"
$tagPrefix = "windows-cuda-v"
$updaterSchema = 2
$maxAssetBytes = 512MB
$maxChecksumBytes = 1MB
$maxArchiveFiles = 10000
$maxExpandedBytes = 512MB
$installedIntegrityConfirmed = $false
$privateRoots = @(
    ".git", ".fm-py", ".fmold", ".framemend-ffmpeg.installing",
    ".framemend-python.installing",
    ".idea", ".pytest_cache", ".ruff_cache", ".streamlit", ".venv",
    "data", "datasets", "dist", "ffmpeg", "gradio_outputs", "logs", "mds",
    "models", "output", "outputs", "python", "user_data", "version",
    "working_dir"
)
$lateLaunchers = @(
    "run.bat",
    "framemend-cli.bat",
    "scripts/portable/launch_windows.ps1",
    "scripts/portable/launch_cli_windows.ps1",
    "scripts/portable/check_update_windows.ps1",
    "scripts/portable/apply_update_windows.ps1"
)

$rootPath = [IO.Path]::GetFullPath($Root).TrimEnd("\")
$dataRoot = Join-Path $rootPath "user_data"
$updatesRoot = Join-Path $dataRoot "updates"
$buildPath = Join-Path $rootPath "PORTABLE_BUILD.json"
$checkStatePath = Join-Path $updatesRoot "check-state.json"
$updateLogPath = Join-Path $updatesRoot "update.log"
$maxUpdateLogBytes = 128KB

function Assert-NoReparseAncestors {
    param([Parameter(Mandatory = $true)][string]$Path)
    $current = [IO.Path]::GetFullPath($Path).TrimEnd("\")
    while (-not (Test-Path -LiteralPath $current) -and $current) {
        $current = Split-Path -Parent $current
    }
    while ($current) {
        $item = Get-Item -LiteralPath $current -Force
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Updater paths cannot traverse a reparse point: $current"
        }
        $parent = Split-Path -Parent $current
        if (-not $parent -or $parent -eq $current) { break }
        $current = $parent
    }
}

function Test-PrivateRelativePath {
    param([Parameter(Mandatory = $true)][string]$Path)
    $first = (Assert-RelativePath -Path $Path).Split("/")[0].ToLowerInvariant()
    return (
        $privateRoots -contains $first -or
        $first.StartsWith("python.previous.", [StringComparison]::OrdinalIgnoreCase) -or
        $first.StartsWith("ffmpeg.previous.", [StringComparison]::OrdinalIgnoreCase) -or
        $first -in @(
            ".fm-py",
            ".fmold",
            ".framemend-python.installing",
            ".framemend-ffmpeg.installing"
        )
    )
}

function Assert-PathUnder {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$AllowedRoot,
        [Parameter()][switch]$AllowRoot
    )
    $full = [IO.Path]::GetFullPath($Path)
    $allowed = [IO.Path]::GetFullPath($AllowedRoot).TrimEnd("\")
    $isRoot = $full.Equals($allowed, [StringComparison]::OrdinalIgnoreCase)
    if ((-not $AllowRoot -or -not $isRoot) -and -not $full.StartsWith(
        $allowed + "\",
        [StringComparison]::OrdinalIgnoreCase
    )) {
        throw "Refusing a path outside $allowed`: $full"
    }
    Assert-NoReparseAncestors -Path $full
    return $full
}

function Assert-RelativePath {
    param([Parameter(Mandatory = $true)][string]$Path)
    $normalized = $Path.Replace("\", "/").Trim()
    if (
        [string]::IsNullOrWhiteSpace($normalized) -or
        $normalized.StartsWith("/") -or
        $normalized.Contains(":") -or
        $normalized.Length -gt 1024
    ) {
        throw "Unsafe update path: $Path"
    }
    $parts = @($normalized.Split("/") | Where-Object { $_ -ne "" })
    if ($parts.Count -eq 0 -or $parts -contains "." -or $parts -contains "..") {
        throw "Unsafe update path: $Path"
    }
    foreach ($part in $parts) {
        if (
            $part.Length -gt 255 -or
            $part.EndsWith(".") -or
            $part.EndsWith(" ") -or
            $part -match '[<>:"|?*\x00-\x1f]'
        ) {
            throw "Unsafe Windows update path: $Path"
        }
    }
    return ($parts -join "/")
}

function Write-AtomicJson {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][object]$Value
    )
    New-Item -ItemType Directory -Path (Split-Path -Parent $Path) -Force |
        Out-Null
    $temporary = Assert-PathUnder `
        -Path ($Path + ".tmp." + [Guid]::NewGuid().ToString("N")) `
        -AllowedRoot $dataRoot
    $Value | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $temporary -Encoding UTF8
    if (Test-Path -LiteralPath $Path -PathType Leaf) {
        $replaceBackup = $Path + ".replace-backup"
        [IO.File]::Replace($temporary, $Path, $replaceBackup, $true)
        Remove-Item -LiteralPath $replaceBackup -Force -ErrorAction SilentlyContinue
    } else {
        [IO.File]::Move($temporary, $Path)
    }
}

function Write-UpdateLog {
    param(
        [Parameter(Mandatory = $true)][string]$Outcome,
        [Parameter()][string]$Message = ""
    )
    try {
        Assert-PathUnder -Path $dataRoot -AllowedRoot $rootPath | Out-Null
        Assert-PathUnder -Path $updatesRoot -AllowedRoot $dataRoot | Out-Null
        Assert-PathUnder -Path $updateLogPath -AllowedRoot $updatesRoot | Out-Null
        New-Item -ItemType Directory -Path $updatesRoot -Force | Out-Null
        $safeMessage = [regex]::Replace(
            $Message,
            '(?i)https?://\S+',
            '[URL omitted]'
        ).Replace("`r", " ").Replace("`n", " ").Trim()
        if ($safeMessage.Length -gt 1024) {
            $safeMessage = $safeMessage.Substring(0, 1024) + "..."
        }
        $line = (
            [DateTimeOffset]::UtcNow.ToString("o") +
            " | " + $Outcome +
            $(if ($safeMessage) { " | " + $safeMessage } else { "" }) +
            [Environment]::NewLine
        )
        $lineBytes = [Text.Encoding]::UTF8.GetByteCount($line)
        if (
            (Test-Path -LiteralPath $updateLogPath -PathType Leaf) -and
            ((Get-Item -LiteralPath $updateLogPath).Length + $lineBytes -gt
                $maxUpdateLogBytes)
        ) {
            $rotated = $updateLogPath + ".1"
            Remove-Item -LiteralPath $rotated -Force -ErrorAction SilentlyContinue
            Move-Item -LiteralPath $updateLogPath -Destination $rotated
        }
        Add-Content -LiteralPath $updateLogPath -Value $line.TrimEnd("`r", "`n") -Encoding UTF8
    } catch {
        # Diagnostics must never make an otherwise safe update check fail.
    }
}

function ConvertTo-AppVersion {
    param([Parameter(Mandatory = $true)][string]$Value)
    $match = [regex]::Match(
        $Value.Trim(),
        '^(?:v)?(?<major>0|[1-9]\d*)\.(?<minor>0|[1-9]\d*)\.(?<patch>0|[1-9]\d*)(?:-rc\.(?<rc>0|[1-9]\d*))?$'
    )
    if (-not $match.Success) { throw "Unsupported release version: $Value" }
    $isRc = $match.Groups["rc"].Success
    $major = [int]$match.Groups["major"].Value
    $minor = [int]$match.Groups["minor"].Value
    $patch = [int]$match.Groups["patch"].Value
    $rc = $(if ($isRc) { [int]$match.Groups["rc"].Value } else { [int]::MaxValue })
    $canonical = "$major.$minor.$patch" + $(if ($isRc) { "-rc.$rc" } else { "" })
    return [pscustomobject]@{
        Major = $major; Minor = $minor; Patch = $patch; Rc = $rc
        IsReleaseCandidate = $isRc; Canonical = $canonical
    }
}

function Compare-AppVersion {
    param([Parameter(Mandatory = $true)]$Left, [Parameter(Mandatory = $true)]$Right)
    foreach ($property in @("Major", "Minor", "Patch", "Rc")) {
        if ($Left.$property -lt $Right.$property) { return -1 }
        if ($Left.$property -gt $Right.$property) { return 1 }
    }
    return 0
}

function Get-InstalledVersion {
    param([Parameter(Mandatory = $true)]$Build)
    if ($Build.PSObject.Properties.Name -contains "application_version") {
        return [string]$Build.application_version
    }
    $initPath = Join-Path $rootPath "framemend\__init__.py"
    $match = [regex]::Match(
        (Get-Content -LiteralPath $initPath -Raw),
        '(?m)^__version__\s*=\s*["''](?<version>[^"'']+)["'']'
    )
    if (-not $match.Success) { throw "Could not determine installed version." }
    return $match.Groups["version"].Value
}

function Assert-InstalledCommit {
    param([Parameter(Mandatory = $true)]$Build)
    $installedManifestPath = Join-Path $rootPath "UPDATE_MANIFEST.json"
    $installedLauncherPath = Join-Path $rootPath "launcher.dat"
    if (
        -not (Test-Path -LiteralPath $installedManifestPath -PathType Leaf) -or
        -not (Test-Path -LiteralPath $installedLauncherPath -PathType Leaf)
    ) {
        throw "Installed update ownership metadata is missing."
    }
    $manifestBytes = [IO.File]::ReadAllBytes($installedManifestPath)
    $manifest = [Text.Encoding]::UTF8.GetString($manifestBytes) | ConvertFrom-Json
    $launcher = Get-Content -LiteralPath $installedLauncherPath -Raw | ConvertFrom-Json
    Assert-ExactKeys -Object $manifest -Keys @(
        "schema", "product", "version", "release_tag", "source_commit",
        "archive_root", "minimum_updater_schema", "files", "delete"
    ) -Label "installed UPDATE_MANIFEST.json"
    Assert-ExactKeys -Object $launcher -Keys @(
        "schema", "product", "application_version", "release_tag",
        "source_commit", "updater_schema", "update_manifest_sha256"
    ) -Label "installed launcher.dat"
    $expectedVersion = [string]$Build.application_version
    $expectedTag = [string]$Build.release_tag
    $expectedCommit = [string]$Build.source_commit
    if (
        [int]$Build.build_schema -ne 6 -or
        [int]$Build.updater_schema -ne $updaterSchema -or
        $Build.updater_aware -ne $true -or
        [string]$Build.update_repository -cne $repository -or
        [string]$Build.update_manifest -cne "UPDATE_MANIFEST.json" -or
        [string]$Build.commit_marker_file -cne "launcher.dat" -or
        [int]$manifest.schema -ne 1 -or
        [int]$manifest.minimum_updater_schema -ne $updaterSchema -or
        [string]$manifest.product -cne $product -or
        [string]$manifest.version -cne $expectedVersion -or
        [string]$manifest.release_tag -cne $expectedTag -or
        [string]$manifest.source_commit -cne $expectedCommit -or
        [int]$launcher.schema -ne 1 -or
        [int]$launcher.updater_schema -ne $updaterSchema -or
        [string]$launcher.product -cne $product -or
        [string]$launcher.application_version -cne $expectedVersion -or
        [string]$launcher.release_tag -cne $expectedTag -or
        [string]$launcher.source_commit -cne $expectedCommit
    ) {
        throw "Installed portable identity metadata disagrees."
    }
    [void](ConvertTo-AppVersion -Value $expectedVersion)
    if ($expectedTag -cne ($tagPrefix + $expectedVersion)) {
        throw "Installed portable release tag is not canonical."
    }
    if ($expectedCommit -notmatch '^[a-f0-9]{40}(?:[a-f0-9]{24})?$') {
        throw "Installed portable source commit is invalid."
    }
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $manifestSha = ([BitConverter]::ToString(
            $sha.ComputeHash($manifestBytes)
        )).Replace("-", "").ToLowerInvariant()
    } finally { $sha.Dispose() }
    if ([string]$launcher.update_manifest_sha256 -cne $manifestSha) {
        throw "Installed launcher.dat does not bind UPDATE_MANIFEST.json."
    }
}

function Test-PrivatePythonActive {
    $privatePython = [IO.Path]::GetFullPath((Join-Path $rootPath "python\python.exe"))
    try {
        $active = @(
            Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
                Where-Object {
                    $_.ExecutablePath -and
                    [IO.Path]::GetFullPath([string]$_.ExecutablePath).Equals(
                        $privatePython,
                        [StringComparison]::OrdinalIgnoreCase
                    )
                }
        )
        return $active.Count -gt 0
    } catch {
        Write-Warning "Could not safely inspect active FrameMend processes."
        return $true
    }
}

function Recover-InterruptedUpdates {
    if (-not (Test-Path -LiteralPath $updatesRoot -PathType Container)) { return }
    foreach ($directory in @(Get-ChildItem -LiteralPath $updatesRoot -Directory -Force)) {
        Assert-PathUnder -Path $directory.FullName -AllowedRoot $updatesRoot | Out-Null
        if (-not (Split-Path -Parent $directory.FullName).Equals(
            $updatesRoot,
            [StringComparison]::OrdinalIgnoreCase
        )) { throw "Update transaction directory is not directly below updates." }
        $journalPath = Join-Path $directory.FullName "update-journal.json"
        if (-not (Test-Path -LiteralPath $journalPath -PathType Leaf)) { continue }
        try {
            $journal = Get-Content -LiteralPath $journalPath -Raw | ConvertFrom-Json
            Assert-ExactKeys -Object $journal -Label "update recovery journal" -Keys @(
                "schema", "product", "phase", "updated_utc", "root",
                "staged_root", "operations", "error"
            )
            if (
                [int]$journal.schema -ne 1 -or
                [string]$journal.product -cne $product -or
                [string]$journal.root -cne $rootPath
            ) { throw "Update recovery journal has invalid identity metadata." }
            $phase = [string]$journal.phase
            if ($phase -in @("applied", "rolled-back")) { continue }
            if ($phase -notin @("validated", "applying", "rolling-back")) {
                throw "Interrupted update journal has unsafe phase '$phase'."
            }
            $transactionHelper = Join-Path $directory.FullName "apply_update_windows.ps1"
            Assert-PathUnder `
                -Path $transactionHelper -AllowedRoot $directory.FullName |
                Out-Null
            if (
                -not (Test-Path -LiteralPath $transactionHelper -PathType Leaf) -or
                -not (Split-Path -Parent $transactionHelper).Equals(
                    $directory.FullName,
                    [StringComparison]::OrdinalIgnoreCase
                )
            ) {
                throw "Transaction-owned recovery helper is missing."
            }
            Write-Host "Recovering an interrupted FrameMend update..." -ForegroundColor Yellow
            & powershell.exe `
                -NoLogo -NoProfile -ExecutionPolicy Bypass `
                -File $transactionHelper `
                -Root $rootPath `
                -RecoverJournal $journalPath `
                -NoRelaunch
            if ($LASTEXITCODE -ne 0) {
                throw "Interrupted update rollback returned $LASTEXITCODE"
            }
            Write-UpdateLog -Outcome "recovered" -Message "Interrupted update rolled back."
        } catch {
            throw "Could not recover interrupted update $journalPath`: $_"
        }
    }
}

function Read-ZipBytes {
    param([Parameter(Mandatory = $true)]$Entry, [int]$Maximum = 4194304)
    if ([long]$Entry.Length -gt $Maximum) {
        throw "Update metadata is unexpectedly large: $($Entry.FullName)"
    }
    $stream = $Entry.Open()
    try {
        $memory = New-Object IO.MemoryStream
        try {
            $stream.CopyTo($memory)
            return $memory.ToArray()
        } finally { $memory.Dispose() }
    } finally { $stream.Dispose() }
}

function Get-Sha256Bytes {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString($sha.ComputeHash($Bytes))).Replace(
            "-", ""
        ).ToLowerInvariant()
    } finally { $sha.Dispose() }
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

function Assert-ExactKeys {
    param(
        [Parameter(Mandatory = $true)]$Object,
        [Parameter(Mandatory = $true)][string[]]$Keys,
        [Parameter(Mandatory = $true)][string]$Label
    )
    $actual = @($Object.PSObject.Properties.Name)
    if (
        $actual.Count -ne $Keys.Count -or
        @($Keys | Where-Object { $_ -notin $actual }).Count -gt 0
    ) { throw "$Label has an unexpected exact key set." }
}

function Assert-ArchiveContract {
    param(
        [Parameter(Mandatory = $true)][string]$ArchivePath,
        [Parameter(Mandatory = $true)][string]$ExpectedVersion,
        [Parameter(Mandatory = $true)][string]$ExpectedTag
    )
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $expectedRoot = "FM"
    $zip = [IO.Compression.ZipFile]::OpenRead($ArchivePath)
    try {
        $entries = @($zip.Entries | Where-Object { $_.Name -ne "" })
        if ($entries.Count -eq 0 -or $entries.Count -gt $maxArchiveFiles) {
            throw "Update archive file count is outside safe limits."
        }
        $expanded = [long](($entries | Measure-Object Length -Sum).Sum)
        if ($expanded -gt $maxExpandedBytes) {
            throw "Update archive exceeds the expanded-size limit."
        }
        $byRelative = @{}
        foreach ($entry in $entries) {
            $full = Assert-RelativePath -Path $entry.FullName
            $parts = $full.Split("/")
            if ($parts.Count -lt 2 -or $parts[0] -cne $expectedRoot) {
                throw "Update archive has an unexpected top-level path."
            }
            $relative = Assert-RelativePath -Path ($parts[1..($parts.Count - 1)] -join "/")
            $key = $relative.ToLowerInvariant()
            if ($byRelative.ContainsKey($key)) { throw "Duplicate update path: $relative" }
            if (Test-PrivateRelativePath -Path $relative) {
                throw "Update archive contains protected private state: $relative"
            }
            $byRelative[$key] = $entry
        }
        foreach ($metadata in @("UPDATE_MANIFEST.json", "launcher.dat")) {
            if (-not $byRelative.ContainsKey($metadata.ToLowerInvariant())) {
                throw "Update archive is missing $metadata"
            }
        }

        $manifestBytes = Read-ZipBytes -Entry $byRelative["update_manifest.json"]
        $launcherBytes = Read-ZipBytes -Entry $byRelative["launcher.dat"]
        $manifest = [Text.Encoding]::UTF8.GetString($manifestBytes) | ConvertFrom-Json
        $launcher = [Text.Encoding]::UTF8.GetString($launcherBytes) | ConvertFrom-Json
        Assert-ExactKeys -Object $manifest -Label "UPDATE_MANIFEST.json" -Keys @(
            "schema", "product", "version", "release_tag", "source_commit",
            "archive_root", "minimum_updater_schema", "files", "delete"
        )
        Assert-ExactKeys -Object $launcher -Label "launcher.dat" -Keys @(
            "schema", "product", "application_version", "release_tag",
            "source_commit", "updater_schema", "update_manifest_sha256"
        )
        if (
            [int]$manifest.schema -ne 1 -or
            [int]$manifest.minimum_updater_schema -ne $updaterSchema -or
            [string]$manifest.product -cne $product -or
            [string]$manifest.version -cne $ExpectedVersion -or
            [string]$manifest.release_tag -cne $ExpectedTag -or
            [string]$manifest.archive_root -cne $expectedRoot -or
            [string]$manifest.source_commit -notmatch '^[a-fA-F0-9]{40}([a-fA-F0-9]{24})?$'
        ) { throw "Update manifest identity does not match the release." }
        $manifestSha = Get-Sha256Bytes -Bytes $manifestBytes
        if (
            [int]$launcher.schema -ne 1 -or
            [int]$launcher.updater_schema -ne $updaterSchema -or
            [string]$launcher.product -cne $product -or
            [string]$launcher.application_version -cne $ExpectedVersion -or
            [string]$launcher.release_tag -cne $ExpectedTag -or
            [string]$launcher.source_commit -cne ([string]$manifest.source_commit).ToLowerInvariant() -or
            [string]$launcher.update_manifest_sha256 -cne $manifestSha
        ) { throw "launcher.dat does not commit the selected update manifest." }

        $files = New-Object 'Collections.Generic.HashSet[string]' (
            [StringComparer]::OrdinalIgnoreCase
        )
        foreach ($record in @($manifest.files)) {
            Assert-ExactKeys -Object $record -Label "manifest file record" -Keys @(
                "path", "size", "sha256"
            )
            $relative = Assert-RelativePath -Path ([string]$record.path)
            if ($relative -in @("UPDATE_MANIFEST.json", "launcher.dat")) {
                throw "Metadata files cannot hash themselves."
            }
            if (Test-PrivateRelativePath -Path $relative) {
                throw "Manifest file targets private state: $relative"
            }
            if (-not $files.Add($relative)) { throw "Duplicate manifest file: $relative" }
            if (
                [long]$record.size -lt 0 -or
                [long]$record.size -gt $maxExpandedBytes -or
                [string]$record.sha256 -notmatch '^[a-fA-F0-9]{64}$'
            ) { throw "Invalid manifest metadata for $relative" }
            $key = $relative.ToLowerInvariant()
            if (-not $byRelative.ContainsKey($key)) {
                throw "Manifest file is absent from archive: $relative"
            }
            if ([long]$byRelative[$key].Length -ne [long]$record.size) {
                throw "Archive size disagrees for $relative"
            }
        }
        foreach ($requiredLauncher in $lateLaunchers) {
            if (-not $files.Contains($requiredLauncher)) {
                throw "Update omits managed launcher $requiredLauncher"
            }
        }
        foreach ($key in $byRelative.Keys) {
            if (
                $key -notin @("update_manifest.json", "launcher.dat") -and
                -not $files.Contains($key)
            ) { throw "Archive contains unmanaged file: $key" }
        }
        $deletions = New-Object 'Collections.Generic.HashSet[string]' (
            [StringComparer]::OrdinalIgnoreCase
        )
        foreach ($rawDeletion in @($manifest.delete)) {
            $deletion = Assert-RelativePath -Path ([string]$rawDeletion)
            if (
                (Test-PrivateRelativePath -Path $deletion) -or
                -not $deletions.Add($deletion) -or
                $files.Contains($deletion)
            ) { throw "Invalid manifest deletion path: $deletion" }
        }

        $portableKey = "portable_build.json"
        if (-not $byRelative.ContainsKey($portableKey)) {
            throw "Update is missing PORTABLE_BUILD.json"
        }
        $portable = [Text.Encoding]::UTF8.GetString(
            (Read-ZipBytes -Entry $byRelative[$portableKey])
        ) | ConvertFrom-Json
        if (
            [string]$portable.package_flavor -cne "starter" -or
            $portable.release_eligible -ne $true -or
            [string]$portable.application_version -cne $ExpectedVersion -or
            [string]$portable.release_tag -cne $ExpectedTag -or
            [int]$portable.updater_schema -ne $updaterSchema -or
            [string]$portable.update_repository -cne $repository -or
            $portable.immutable_release_required -ne $true -or
            [string]$portable.update_manifest -cne "UPDATE_MANIFEST.json" -or
            [string]$portable.commit_marker_file -cne "launcher.dat"
        ) { throw "PORTABLE_BUILD.json does not authorize this update." }

        return [pscustomobject]@{
            Manifest = $manifest
            Launcher = $launcher
            ArchiveRoot = $expectedRoot
        }
    } finally { $zip.Dispose() }
}

function Get-BoundedDownload {
    param(
        [Parameter(Mandatory = $true)][Uri]$Uri,
        [Parameter(Mandatory = $true)][string]$Destination,
        [Parameter(Mandatory = $true)][long]$ExpectedSize,
        [Parameter(Mandatory = $true)][long]$MaximumSize
    )
    if ($ExpectedSize -le 0 -or $ExpectedSize -gt $MaximumSize) {
        throw "Release asset size is outside the updater limit."
    }
    Add-Type -AssemblyName System.Net.Http
    $handler = New-Object Net.Http.HttpClientHandler
    $handler.AllowAutoRedirect = $true
    $handler.MaxAutomaticRedirections = 5
    $client = New-Object Net.Http.HttpClient($handler)
    $client.Timeout = [TimeSpan]::FromMinutes(2)
    [void]$client.DefaultRequestHeaders.UserAgent.ParseAdd("FrameMend-Portable-Updater")
    $partial = $Destination + ".part"
    try {
        $response = $client.GetAsync(
            $Uri,
            [Net.Http.HttpCompletionOption]::ResponseHeadersRead
        ).GetAwaiter().GetResult()
        try {
            $response.EnsureSuccessStatusCode()
            $finalUri = $response.RequestMessage.RequestUri
            $allowedFinalHosts = @(
                "github.com",
                "release-assets.githubusercontent.com",
                "objects.githubusercontent.com"
            )
            $hasUnexpectedQuery = (
                $finalUri.Host -eq "github.com" -and
                -not [string]::IsNullOrEmpty($finalUri.Query)
            )
            if (
                $finalUri.Scheme -ne "https" -or
                $finalUri.Host -notin $allowedFinalHosts -or
                -not $finalUri.IsDefaultPort -or
                $hasUnexpectedQuery -or
                -not [string]::IsNullOrEmpty($finalUri.Fragment) -or
                -not [string]::IsNullOrEmpty($finalUri.UserInfo)
            ) { throw "Release download redirected to an unexpected host." }
            if (
                $response.Content.Headers.ContentLength.HasValue -and
                $response.Content.Headers.ContentLength.Value -ne $ExpectedSize
            ) { throw "Release server reported an unexpected asset length." }
            $input = $response.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
            try {
                $output = New-Object IO.FileStream(
                    $partial,
                    [IO.FileMode]::CreateNew,
                    [IO.FileAccess]::Write,
                    [IO.FileShare]::None
                )
                try {
                    $buffer = New-Object byte[] (1024 * 1024)
                    [long]$total = 0
                    while (($read = $input.Read($buffer, 0, $buffer.Length)) -gt 0) {
                        $total += $read
                        if ($total -gt $ExpectedSize -or $total -gt $MaximumSize) {
                            throw "Release asset exceeded its declared size."
                        }
                        $output.Write($buffer, 0, $read)
                    }
                    if ($total -ne $ExpectedSize) {
                        throw "Release asset length did not match GitHub metadata."
                    }
                } finally { $output.Dispose() }
            } finally { $input.Dispose() }
        } finally { $response.Dispose() }
        [IO.File]::Move($partial, $Destination)
    } finally {
        $client.Dispose()
        $handler.Dispose()
        if (Test-Path -LiteralPath $partial -PathType Leaf) {
            Remove-Item -LiteralPath $partial -Force
        }
    }
}

function Invoke-PythonArchiveValidator {
    param(
        [Parameter(Mandatory = $true)][string]$ArchivePath,
        [Parameter(Mandatory = $true)][string]$ExpectedVersion,
        [Parameter(Mandatory = $true)][string]$ExpectedTag,
        [Parameter(Mandatory = $true)][string]$WorkRoot
    )
    $python = Join-Path $rootPath "python\python.exe"
    $validator = Join-Path $rootPath "framemend\updater.py"
    if (
        -not (Test-Path -LiteralPath $python -PathType Leaf) -or
        -not (Test-Path -LiteralPath $validator -PathType Leaf)
    ) { return $null }
    # Keep archive extraction shallow. The payload itself has a single FM root.
    $staging = Join-Path $WorkRoot "p"
    $resultPath = Join-Path $WorkRoot "python-validator.json"
    $validatorOutputPath = Join-Path $WorkRoot "python-validator-output.log"
    if (Test-Path -LiteralPath $staging) {
        throw "Python validator staging path already exists."
    }
    & $python -m framemend.updater inspect-archive `
        --archive $ArchivePath `
        --staging-dir $staging `
        --expected-version $ExpectedVersion `
        --expected-tag $ExpectedTag `
        --json-out $resultPath *> $validatorOutputPath
    $validatorExitCode = $LASTEXITCODE
    if ($validatorExitCode -ne 0 -or -not (Test-Path -LiteralPath $resultPath -PathType Leaf)) {
        throw "The installed Python updater validator rejected the release."
    }
    $result = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
    $validatedPath = Assert-PathUnder `
        -Path ([string]$result.payload_root) `
        -AllowedRoot $staging
    if (-not ($validatedPath -is [string]) -or [string]::IsNullOrWhiteSpace($validatedPath)) {
        throw "Python updater validator did not return one payload path."
    }
    return [string]$validatedPath
}

function Get-WaitProcessIds {
    try {
        $checker = Get-CimInstance Win32_Process -Filter "ProcessId=$PID"
        $launcherPid = [int]$checker.ParentProcessId
        if ($launcherPid -le 0) { throw "missing parent" }
        return @($launcherPid)
    } catch { throw "Could not identify the old launcher process safely." }
}

function Confirm-Update {
    param(
        [Parameter(Mandatory = $true)][string]$Installed,
        [Parameter(Mandatory = $true)][string]$Available,
        [Parameter(Mandatory = $true)][long]$DownloadBytes
    )
    $sizeMiB = [Math]::Round($DownloadBytes / 1MB, 1)
    $message = @"
FrameMend Portable $Available is available.

Installed: $Installed
Download: $sizeMiB MiB

Update now and reopen FrameMend?
"@
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $choice = [Windows.Forms.MessageBox]::Show(
            $message,
            "FrameMend Portable update",
            [Windows.Forms.MessageBoxButtons]::YesNo,
            [Windows.Forms.MessageBoxIcon]::Information,
            [Windows.Forms.MessageBoxDefaultButton]::Button2
        )
        return $choice -eq [Windows.Forms.DialogResult]::Yes
    } catch {
        Write-Host ""
        Write-Host $message -ForegroundColor Cyan
        return (Read-Host "Update? [y/N]").Trim() -match '^(?i:y|yes)$'
    }
}

try {
    Assert-NoReparseAncestors -Path $rootPath
    if (-not (Test-Path -LiteralPath $buildPath -PathType Leaf)) { exit 0 }
    try {
        $build = Get-Content -LiteralPath $buildPath -Raw | ConvertFrom-Json
    } catch {
        Write-UpdateLog -Outcome "blocked-invalid-install" -Message "PORTABLE_BUILD.json is unreadable."
        Write-Warning "Installed portable build metadata is unreadable."
        exit $recoveryFailureExitCode
    }
    if (
        [string]$build.package_flavor -cne "starter" -or
        $build.release_eligible -ne $true
    ) { exit 0 }
    Assert-PathUnder -Path $dataRoot -AllowedRoot $rootPath | Out-Null
    New-Item -ItemType Directory -Path $updatesRoot -Force | Out-Null
    Assert-PathUnder -Path $updatesRoot -AllowedRoot $dataRoot | Out-Null
    if (Test-PrivatePythonActive) {
        Write-UpdateLog -Outcome "blocked-busy" -Message "Private FrameMend Python is already active."
        Write-Host "FrameMend is already running; this launch was stopped." -ForegroundColor Yellow
        exit $busyExitCode
    }
    try {
        Recover-InterruptedUpdates
        Assert-InstalledCommit -Build $build
        $installedIntegrityConfirmed = $true
    } catch {
        Write-UpdateLog -Outcome "blocked-recovery" -Message $_.Exception.Message
        Write-Warning $_.Exception.Message
        exit $recoveryFailureExitCode
    }
    if ($RecoveryOnly) { exit 0 }
    if ($env:FRAMEMEND_UPDATE_CHECK -match '^(?i:never|off|0|false|no)$') { exit 0 }
    if (
        -not (Test-Path -LiteralPath (Join-Path $rootPath "python\python.exe") -PathType Leaf) -or
        -not (Test-Path -LiteralPath (Join-Path $rootPath "framemend\updater.py") -PathType Leaf)
    ) {
        # First launch should prepare the private runtime normally. The next
        # launch can update with the strongest validator available.
        exit 0
    }
    $forceCheck = $env:FRAMEMEND_UPDATE_CHECK -match '^(?i:always|force)$'
    if (-not $forceCheck -and (Test-Path -LiteralPath $checkStatePath -PathType Leaf)) {
        try {
            $state = Get-Content -LiteralPath $checkStatePath -Raw | ConvertFrom-Json
            $last = [DateTimeOffset]::Parse([string]$state.last_checked_utc)
            if ([DateTimeOffset]::UtcNow - $last -lt [TimeSpan]::FromDays(1)) {
                exit 0
            }
        } catch { Write-Warning "Ignoring unreadable update check state." }
    }

    $installedText = Get-InstalledVersion -Build $build
    $installed = ConvertTo-AppVersion -Value $installedText
    try {
        $releaseResponse = Invoke-RestMethod `
                -UseBasicParsing `
                -Uri "https://api.github.com/repos/$repository/releases?per_page=30" `
                -TimeoutSec 10 `
                -Headers @{
                    "Accept" = "application/vnd.github+json"
                    "User-Agent" = "FrameMend-Portable-Updater"
                    "X-GitHub-Api-Version" = "2026-03-10"
                }
        $releases = @($releaseResponse)
    } catch {
        Write-Warning "Could not check for a FrameMend update; continuing offline."
        Write-UpdateLog -Outcome "network-error" -Message "GitHub release check failed."
        Write-AtomicJson -Path $checkStatePath -Value ([ordered]@{
            schema = 1
            last_checked_utc = [DateTimeOffset]::UtcNow.ToString("o")
            installed_version = $installedText
            outcome = "network-error"
        })
        exit 0
    }
    Write-AtomicJson -Path $checkStatePath -Value ([ordered]@{
        schema = 1
        last_checked_utc = [DateTimeOffset]::UtcNow.ToString("o")
        installed_version = $installedText
    })

    $stableOnly = (
        ($build.PSObject.Properties.Name -contains "update_channel") -and
        [string]$build.update_channel -eq "stable"
    )
    $seenVersions = New-Object 'Collections.Generic.HashSet[string]' (
        [StringComparer]::Ordinal
    )
    $candidates = @()
    foreach ($release in $releases) {
        if (
            -not ($release.draft -is [bool]) -or
            -not ($release.prerelease -is [bool])
        ) { throw "GitHub release Boolean metadata is malformed." }
        if ($release.draft -ne $false) { continue }
        $tag = [string]$release.tag_name
        if (-not $tag.StartsWith($tagPrefix, [StringComparison]::Ordinal)) { continue }
        try { $version = ConvertTo-AppVersion -Value $tag.Substring($tagPrefix.Length) }
        catch { continue }
        if ($tag -cne ($tagPrefix + $version.Canonical)) { continue }
        if ([bool]$release.prerelease -ne $version.IsReleaseCandidate) {
            throw "GitHub prerelease metadata disagrees with tag $tag"
        }
        if (-not $seenVersions.Add($version.Canonical)) {
            throw "GitHub returned duplicate valid release version $($version.Canonical)"
        }
        if ($stableOnly -and $version.IsReleaseCandidate) { continue }
        if (
            -not ($release.PSObject.Properties.Name -contains "immutable") -or
            -not ($release.immutable -is [bool]) -or
            $release.immutable -ne $true
        ) {
            continue
        }
        if ((Compare-AppVersion -Left $version -Right $installed) -le 0) { continue }
        $candidates += [pscustomobject]@{
            Release = $release; Version = $version; Tag = $tag
        }
    }
    if ($candidates.Count -eq 0) { exit 0 }
    $candidate = $candidates[0]
    foreach ($item in $candidates) {
        if ((Compare-AppVersion -Left $item.Version -Right $candidate.Version) -gt 0) {
            $candidate = $item
        }
    }
    $assetName = "FrameMend-Portable-Windows-CUDA-v$($candidate.Version.Canonical).zip"
    $checksumName = $assetName + ".sha256"
    $assets = @($candidate.Release.assets)
    $zipAssets = @($assets | Where-Object { [string]$_.name -ceq $assetName })
    $checksumAssets = @($assets | Where-Object { [string]$_.name -ceq $checksumName })
    if ($zipAssets.Count -ne 1 -or $checksumAssets.Count -ne 1) {
        throw "Release does not have one exact ZIP/checksum pair."
    }
    $zipAsset = $zipAssets[0]
    $checksumAsset = $checksumAssets[0]
    if (
        [string]$zipAsset.state -cne "uploaded" -or
        [long]$zipAsset.size -le 0 -or [long]$zipAsset.size -gt $maxAssetBytes -or
        [string]$checksumAsset.state -cne "uploaded" -or
        [long]$checksumAsset.size -le 0 -or [long]$checksumAsset.size -gt $maxChecksumBytes -or
        [string]$zipAsset.digest -notmatch '^sha256:[a-fA-F0-9]{64}$' -or
        [string]$checksumAsset.digest -notmatch '^sha256:[a-fA-F0-9]{64}$'
    ) { throw "Release assets are not immutable uploaded files within limits." }
    if (-not (Confirm-Update `
        -Installed $installedText `
        -Available $candidate.Version.Canonical `
        -DownloadBytes ([long]$zipAsset.size
    ))) {
        Write-Host "Update postponed. Starting the installed version."
        exit 0
    }
    if (Test-PrivatePythonActive) {
        Write-UpdateLog -Outcome "blocked-busy" -Message "FrameMend began running before download."
        Write-Warning "FrameMend began running elsewhere; update deferred."
        exit $busyExitCode
    }

    $workRoot = Assert-PathUnder `
        -Path (Join-Path $updatesRoot (
            $candidate.Tag + "-" + [Guid]::NewGuid().ToString("N")
        )) `
        -AllowedRoot $dataRoot
    New-Item -ItemType Directory -Path $workRoot -Force | Out-Null
    $archivePath = Join-Path $workRoot $assetName
    $checksumPath = Join-Path $workRoot $checksumName
    foreach ($pair in @(
        @($zipAsset, $archivePath, $maxAssetBytes),
        @($checksumAsset, $checksumPath, $maxChecksumBytes)
    )) {
        $asset = $pair[0]
        $destination = [string]$pair[1]
        $uri = [Uri]([string]$asset.browser_download_url)
        $expectedPath = "/$repository/releases/download/$($candidate.Tag)/$([string]$asset.name)"
        if (
            $uri.Scheme -ne "https" -or $uri.Host -ne "github.com" -or
            -not $uri.IsDefaultPort -or
            -not [string]::IsNullOrEmpty($uri.Query) -or
            -not [string]::IsNullOrEmpty($uri.Fragment) -or
            -not [string]::IsNullOrEmpty($uri.UserInfo) -or
            $uri.AbsolutePath -cne $expectedPath
        ) { throw "Refusing an unexpected release-asset URL." }
        Get-BoundedDownload `
            -Uri $uri -Destination $destination `
            -ExpectedSize ([long]$asset.size) -MaximumSize ([long]$pair[2])
    }
    if ((Get-Item -LiteralPath $archivePath).Length -ne [long]$zipAsset.size) {
        throw "Downloaded ZIP length differs from GitHub metadata."
    }
    $checksumLines = @(Get-Content -LiteralPath $checksumPath |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
    if ($checksumLines.Count -ne 1) { throw "Malformed checksum asset." }
    $checksumMatch = [regex]::Match(
        $checksumLines[0].Trim(),
        ('^(?<sha>[a-fA-F0-9]{64})\s+\*?' + [regex]::Escape($assetName) + '$')
    )
    if (-not $checksumMatch.Success) { throw "Checksum does not bind exact ZIP." }
    $actualSha = Get-Sha256Hex -Path $archivePath
    $actualChecksumSha = Get-Sha256Hex -Path $checksumPath
    if (
        $actualSha -ne $checksumMatch.Groups["sha"].Value.ToLowerInvariant() -or
        $actualSha -ne ([string]$zipAsset.digest).Substring(7).ToLowerInvariant() -or
        $actualChecksumSha -ne (
            [string]$checksumAsset.digest
        ).Substring(7).ToLowerInvariant()
    ) { throw "Downloaded release failed SHA-256 verification." }

    $contract = Assert-ArchiveContract `
        -ArchivePath $archivePath `
        -ExpectedVersion $candidate.Version.Canonical `
        -ExpectedTag $candidate.Tag
    $validatedStagedRoot = Invoke-PythonArchiveValidator `
        -ArchivePath $archivePath `
        -ExpectedVersion $candidate.Version.Canonical `
        -ExpectedTag $candidate.Tag `
        -WorkRoot $workRoot
    if ($null -eq $validatedStagedRoot) {
        throw "The private Python updater validator is unavailable."
    }
    if (
        -not ($validatedStagedRoot -is [string]) -or
        [string]::IsNullOrWhiteSpace($validatedStagedRoot)
    ) { throw "The private Python updater validator returned invalid staging data." }
    $stagedRoot = [string]$validatedStagedRoot
    foreach ($record in @($contract.Manifest.files)) {
        $relative = Assert-RelativePath -Path ([string]$record.path)
        $file = Assert-PathUnder `
            -Path (Join-Path $stagedRoot $relative.Replace("/", "\")) `
            -AllowedRoot $stagedRoot
        if (
            -not (Test-Path -LiteralPath $file -PathType Leaf) -or
            (Get-Item -LiteralPath $file).Length -ne [long]$record.size -or
            (Get-Sha256Hex -Path $file) -ne
                ([string]$record.sha256).ToLowerInvariant()
        ) { throw "Staged update verification failed for $relative" }
    }

    $incomingHelper = Join-Path $stagedRoot "scripts\portable\apply_update_windows.ps1"
    $detachedHelper = Join-Path $workRoot "apply_update_windows.ps1"
    Copy-Item -LiteralPath $incomingHelper -Destination $detachedHelper
    $waitText = ((Get-WaitProcessIds) -join ",")
    foreach ($value in @(
        $detachedHelper, $rootPath, $stagedRoot, $workRoot, $waitText
    )) {
        if ($value.Contains('"')) { throw "A launcher path contains a quote." }
    }
    $arguments = @(
        "-NoLogo", "-NoProfile", "-ExecutionPolicy Bypass",
        ('-File "' + $detachedHelper + '"'),
        ('-Root "' + $rootPath + '"'),
        ('-StagedRoot "' + $stagedRoot + '"'),
        ('-TransactionRoot "' + $workRoot + '"'),
        ('-WaitProcessIds "' + $waitText + '"')
    ) -join " "
    Start-Process `
        -FilePath "powershell.exe" -ArgumentList $arguments `
        -WorkingDirectory $rootPath -WindowStyle Normal | Out-Null
    Write-UpdateLog -Outcome "handoff" -Message "Verified update handed to detached applier."
    exit $relaunchExitCode
} catch {
    if (-not $installedIntegrityConfirmed) {
        Write-UpdateLog -Outcome "blocked-invalid-install" -Message $_.Exception.Message
        Write-Warning "FrameMend installation safety check failed: $($_.Exception.Message)"
        exit $recoveryFailureExitCode
    }
    Write-UpdateLog -Outcome "check-failed" -Message $_.Exception.Message
    Write-Warning "FrameMend update was not installed: $($_.Exception.Message)"
    Write-Host "Starting the currently installed version instead." -ForegroundColor Yellow
    exit 0
}
