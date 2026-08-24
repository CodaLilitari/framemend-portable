# Detached, transactional FrameMend Portable update applier.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Root,
    [Parameter()][string]$StagedRoot = "",
    [Parameter()][string]$TransactionRoot = "",
    [Parameter()][string]$WaitProcessIds = "",
    [Parameter()][string]$RecoverJournal = "",
    [Parameter()][switch]$NoRelaunch
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0

$product = "framemend-portable"
$updaterSchema = 2
$expectedArchiveRoot = "FM"
$requiredPrivateRoots = @(
    ".git", ".fm-py", ".fmold", ".framemend-ffmpeg.installing",
    ".framemend-python.installing",
    ".idea", ".pytest_cache", ".ruff_cache", ".streamlit", ".venv",
    "data", "datasets", "dist", "ffmpeg", "gradio_outputs", "logs", "mds",
    "models", "output", "outputs", "python", "user_data", "version",
    "working_dir"
)
$maxJournalOperations = 10000
$rootPath = [IO.Path]::GetFullPath($Root).TrimEnd("\")
$rootPrefix = $rootPath + "\"
$dataRoot = Join-Path $rootPath "user_data"
$updatesRoot = Join-Path $dataRoot "updates"
$recoveryMode = -not [string]::IsNullOrWhiteSpace($RecoverJournal)
if ($recoveryMode) {
    $journalPath = [IO.Path]::GetFullPath($RecoverJournal)
    $workRoot = Split-Path -Parent $journalPath
    $stagePath = ""
} else {
    if (
        [string]::IsNullOrWhiteSpace($StagedRoot) -or
        [string]::IsNullOrWhiteSpace($TransactionRoot)
    ) {
        throw "StagedRoot and TransactionRoot are required for a new transaction."
    }
    $stagePath = [IO.Path]::GetFullPath($StagedRoot).TrimEnd("\")
    $workRoot = [IO.Path]::GetFullPath($TransactionRoot).TrimEnd("\")
    $journalPath = Join-Path $workRoot "update-journal.json"
}
$manifestPath = $(if ($recoveryMode) { "" } else {
    Join-Path $stagePath "UPDATE_MANIFEST.json"
})
$launcherPath = $(if ($recoveryMode) { "" } else {
    Join-Path $stagePath "launcher.dat"
})
$backupRoot = Join-Path $workRoot "backup"
$lockPath = Join-Path $updatesRoot ".apply.lock"
$updateLogPath = Join-Path $updatesRoot "update.log"
$maxUpdateLogBytes = 128KB
$operations = New-Object 'Collections.Generic.List[object]'
$lockStream = $null
$rootMutex = $null
$rootMutexOwned = $false
$applied = $false
$rollbackSucceeded = $false
$suppressRelaunch = $false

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
    $first = (Assert-SafeRelativePath -Path $Path).Split("/")[0].ToLowerInvariant()
    return (
        $requiredPrivateRoots -contains $first -or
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

function Assert-PathUnderRoot {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$AllowedRoot,
        [Parameter()][switch]$AllowRoot
    )
    $fullPath = [IO.Path]::GetFullPath($Path)
    $allowed = [IO.Path]::GetFullPath($AllowedRoot).TrimEnd("\")
    if (
        (-not $AllowRoot -or -not $fullPath.Equals(
            $allowed,
            [StringComparison]::OrdinalIgnoreCase
        )) -and
        -not $fullPath.StartsWith(
            $allowed + "\",
            [StringComparison]::OrdinalIgnoreCase
        )
    ) {
        throw "Refusing a path outside $allowed`: $fullPath"
    }
    Assert-NoReparseAncestors -Path $fullPath
    return $fullPath
}

function Assert-SafeRelativePath {
    param([Parameter(Mandatory = $true)][string]$Path)
    $normalized = $Path.Replace("\", "/").Trim()
    if (
        [string]::IsNullOrWhiteSpace($normalized) -or
        $normalized.StartsWith("/") -or
        $normalized.Contains(":")
    ) {
        throw "Unsafe update path: $Path"
    }
    $parts = @($normalized.Split("/") | Where-Object { $_ -ne "" })
    if ($parts.Count -eq 0 -or $parts -contains ".." -or $parts -contains ".") {
        throw "Unsafe update path: $Path"
    }
    return ($parts -join "/")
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

function Assert-RollbackOperation {
    param([Parameter(Mandatory = $true)]$Operation)
    Assert-ExactKeys -Object $Operation -Label "rollback operation" -Keys @(
        "path", "destination", "backup", "existed", "action"
    )
    $relative = Assert-SafeRelativePath -Path ([string]$Operation.path)
    if (Test-PrivateRelativePath -Path $relative) {
        throw "Rollback operation targets protected private state: $relative"
    }
    if (-not ($Operation.existed -is [bool])) {
        throw "Rollback operation existed flag is not Boolean."
    }
    if ([string]$Operation.action -notin @(
        "pending", "installed", "removed-stale"
    )) { throw "Rollback operation action is invalid." }
    if (
        -not [bool]$Operation.existed -and
        [string]$Operation.backup -cne ""
    ) { throw "Rollback operation has an unexpected backup path." }
    if (
        [bool]$Operation.existed -and
        [string]::IsNullOrWhiteSpace([string]$Operation.backup)
    ) { throw "Rollback operation is missing its backup path." }
    if (
        [string]$Operation.action -ceq "removed-stale" -and
        -not [bool]$Operation.existed
    ) { throw "Removed-file rollback operation has no original file." }
    $expectedDestination = [IO.Path]::GetFullPath(
        (Join-Path $rootPath $relative.Replace("/", "\"))
    )
    $destination = Assert-PathUnderRoot `
        -Path ([string]$Operation.destination) `
        -AllowedRoot $rootPath
    if (-not $destination.Equals(
        $expectedDestination,
        [StringComparison]::OrdinalIgnoreCase
    )) { throw "Rollback destination disagrees with its managed path." }
    if ([bool]$Operation.existed) {
        $expectedBackup = [IO.Path]::GetFullPath(
            (Join-Path $backupRoot $relative.Replace("/", "\"))
        )
        $backup = Assert-PathUnderRoot `
            -Path ([string]$Operation.backup) `
            -AllowedRoot $workRoot
        if (-not $backup.Equals(
            $expectedBackup,
            [StringComparison]::OrdinalIgnoreCase
        )) { throw "Rollback backup disagrees with its managed path." }
    }
    return $relative
}

function Write-UpdateLog {
    param(
        [Parameter(Mandatory = $true)][string]$Outcome,
        [Parameter()][string]$Message = ""
    )
    try {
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
            $(if ($safeMessage) { " | " + $safeMessage } else { "" })
        )
        $lineBytes = [Text.Encoding]::UTF8.GetByteCount(
            $line + [Environment]::NewLine
        )
        if (
            (Test-Path -LiteralPath $updateLogPath -PathType Leaf) -and
            ((Get-Item -LiteralPath $updateLogPath).Length + $lineBytes -gt
                $maxUpdateLogBytes)
        ) {
            $rotated = $updateLogPath + ".1"
            Remove-Item -LiteralPath $rotated -Force -ErrorAction SilentlyContinue
            Move-Item -LiteralPath $updateLogPath -Destination $rotated
        }
        Add-Content -LiteralPath $updateLogPath -Value $line -Encoding UTF8
    } catch {
        # Diagnostics must never interfere with rollback or application.
    }
}

function Write-Journal {
    param(
        [Parameter(Mandatory = $true)][string]$Phase,
        [Parameter()][string]$ErrorMessage = ""
    )
    $record = [ordered]@{
        schema = 1
        product = $product
        phase = $Phase
        updated_utc = [DateTimeOffset]::UtcNow.ToString("o")
        root = $rootPath
        staged_root = $stagePath
        operations = @($operations | ForEach-Object { $_ })
        error = $ErrorMessage
    }
    $temporary = $journalPath + ".tmp." + [Guid]::NewGuid().ToString("N")
    Assert-PathUnderRoot -Path $temporary -AllowedRoot $updatesRoot | Out-Null
    $record | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $temporary -Encoding UTF8
    if (Test-Path -LiteralPath $journalPath -PathType Leaf) {
        $replaceBackup = $journalPath + ".replace-backup"
        [IO.File]::Replace($temporary, $journalPath, $replaceBackup, $true)
        Remove-Item -LiteralPath $replaceBackup -Force -ErrorAction SilentlyContinue
    } else {
        [IO.File]::Move($temporary, $journalPath)
    }
}

function Wait-ForLauncherExit {
    $ids = @(
        $WaitProcessIds.Split(",") |
            ForEach-Object {
                $parsed = 0
                if ([int]::TryParse($_, [ref]$parsed) -and $parsed -gt 0) {
                    $parsed
                }
            } |
            Select-Object -Unique
    )
    if ($ids.Count -ne 1) {
        $script:suppressRelaunch = $true
        throw "The updater was not given exactly one launcher process ID."
    }
    $deadline = [DateTimeOffset]::UtcNow.AddSeconds(60)
    do {
        $remaining = @(
            $ids | Where-Object {
                Get-Process -Id $_ -ErrorAction SilentlyContinue
            }
        )
        if ($remaining.Count -eq 0) { return }
        Start-Sleep -Milliseconds 200
    } while ([DateTimeOffset]::UtcNow -lt $deadline)
    $script:suppressRelaunch = $true
    throw "Timed out waiting for the old launcher to exit."
}

function Test-PrivatePythonActive {
    $privatePython = [IO.Path]::GetFullPath(
        (Join-Path $rootPath "python\python.exe")
    )
    $processes = @(
        Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
            Where-Object {
                $_.ExecutablePath -and
                [IO.Path]::GetFullPath([string]$_.ExecutablePath).Equals(
                    $privatePython,
                    [StringComparison]::OrdinalIgnoreCase
                )
            }
    )
    return $processes.Count -gt 0
}

function Backup-Destination {
    param([Parameter(Mandatory = $true)][string]$RelativePath)
    $relative = Assert-SafeRelativePath -Path $RelativePath
    $destination = Assert-PathUnderRoot `
        -Path (Join-Path $rootPath $relative.Replace("/", "\")) `
        -AllowedRoot $rootPath
    $backup = Assert-PathUnderRoot `
        -Path (Join-Path $backupRoot $relative.Replace("/", "\")) `
        -AllowedRoot $workRoot
    $existed = Test-Path -LiteralPath $destination -PathType Leaf
    if ($existed) {
        New-Item -ItemType Directory -Path (Split-Path -Parent $backup) -Force |
            Out-Null
        Copy-Item -LiteralPath $destination -Destination $backup -Force
    }
    $operation = [pscustomobject]@{
        path = $relative
        destination = $destination
        backup = $(if ($existed) { $backup } else { "" })
        existed = $existed
        action = "pending"
    }
    $operations.Add($operation)
    Write-Journal -Phase "applying"
    return $operation
}

function Install-FileAtomically {
    param(
        [Parameter(Mandatory = $true)][string]$RelativePath,
        [Parameter(Mandatory = $true)][string]$SourcePath
    )
    $relative = Assert-SafeRelativePath -Path $RelativePath
    $source = Assert-PathUnderRoot -Path $SourcePath -AllowedRoot $stagePath
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        throw "Staged update source is missing: $relative"
    }
    $operation = Backup-Destination -RelativePath $relative
    $destination = $operation.destination
    New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force |
        Out-Null
    $temporary = $destination + ".framemend-update." + [Guid]::NewGuid().ToString("N")
    Assert-PathUnderRoot -Path $temporary -AllowedRoot $rootPath | Out-Null
    Copy-Item -LiteralPath $source -Destination $temporary
    if (Test-Path -LiteralPath $destination -PathType Leaf) {
        $replaceBackup = $destination + ".framemend-replace-backup"
        [IO.File]::Replace($temporary, $destination, $replaceBackup, $true)
        Remove-Item -LiteralPath $replaceBackup -Force -ErrorAction SilentlyContinue
    } else {
        [IO.File]::Move($temporary, $destination)
    }
    $operation.action = "installed"
    Write-Journal -Phase "applying"
}

function Remove-StaleManagedFile {
    param([Parameter(Mandatory = $true)][string]$RelativePath)
    $relative = Assert-SafeRelativePath -Path $RelativePath
    $destination = Assert-PathUnderRoot `
        -Path (Join-Path $rootPath $relative.Replace("/", "\")) `
        -AllowedRoot $rootPath
    if (-not (Test-Path -LiteralPath $destination -PathType Leaf)) { return }
    $operation = Backup-Destination -RelativePath $relative
    Remove-Item -LiteralPath $destination -Force
    $operation.action = "removed-stale"
    Write-Journal -Phase "applying"
}

function Restore-Operation {
    param([Parameter(Mandatory = $true)]$Operation)
    $relative = Assert-RollbackOperation -Operation $Operation
    $expectedDestination = [IO.Path]::GetFullPath(
        (Join-Path $rootPath $relative.Replace("/", "\"))
    )
    $destination = Assert-PathUnderRoot `
        -Path ([string]$Operation.destination) `
        -AllowedRoot $rootPath
    if (-not $destination.Equals(
        $expectedDestination,
        [StringComparison]::OrdinalIgnoreCase
    )) {
        throw "Rollback destination disagrees with its managed path."
    }
    if ([bool]$Operation.existed) {
        $expectedBackup = [IO.Path]::GetFullPath(
            (Join-Path $backupRoot $relative.Replace("/", "\"))
        )
        $backup = Assert-PathUnderRoot `
            -Path ([string]$Operation.backup) `
            -AllowedRoot $workRoot
        if (-not $backup.Equals(
            $expectedBackup,
            [StringComparison]::OrdinalIgnoreCase
        )) {
            throw "Rollback backup disagrees with its managed path."
        }
        if (-not (Test-Path -LiteralPath $backup -PathType Leaf)) {
            throw "Rollback backup is missing: $backup"
        }
        New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force |
            Out-Null
        $temporary = $destination + ".framemend-rollback." + [Guid]::NewGuid().ToString("N")
        Copy-Item -LiteralPath $backup -Destination $temporary
        if (Test-Path -LiteralPath $destination -PathType Leaf) {
            $replaceBackup = $destination + ".framemend-replace-backup"
            [IO.File]::Replace($temporary, $destination, $replaceBackup, $true)
            Remove-Item -LiteralPath $replaceBackup -Force -ErrorAction SilentlyContinue
        } else {
            [IO.File]::Move($temporary, $destination)
        }
    } elseif (Test-Path -LiteralPath $destination -PathType Leaf) {
        Remove-Item -LiteralPath $destination -Force
    }
}

function Start-FrameMend {
    if ($NoRelaunch) { return }
    $launcher = Join-Path $rootPath "run.bat"
    if (-not (Test-Path -LiteralPath $launcher -PathType Leaf)) {
        throw "FrameMend launcher is missing after the update: $launcher"
    }
    $env:FRAMEMEND_UPDATE_CHECK = "never"
    Start-Process -FilePath $launcher -WorkingDirectory $rootPath | Out-Null
}

function Enter-RootMutex {
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [Text.Encoding]::UTF8.GetBytes($rootPath.ToLowerInvariant())
        $identity = ([BitConverter]::ToString(
            $sha.ComputeHash($bytes)
        )).Replace("-", "").Substring(0, 32)
    } finally { $sha.Dispose() }
    $script:rootMutex = New-Object Threading.Mutex(
        $false,
        "Local\FrameMendPortable-$identity"
    )
    try {
        $script:rootMutexOwned = $script:rootMutex.WaitOne(0)
    } catch [Threading.AbandonedMutexException] {
        $script:rootMutexOwned = $true
    }
    if (-not $script:rootMutexOwned) {
        $script:suppressRelaunch = $true
        throw "This FrameMend portable folder is active in another launcher."
    }
}

if ($recoveryMode) {
    try {
        Assert-PathUnderRoot -Path $updatesRoot -AllowedRoot $dataRoot | Out-Null
        Assert-PathUnderRoot -Path $journalPath -AllowedRoot $updatesRoot | Out-Null
        if (
            [IO.Path]::GetFileName($journalPath) -cne "update-journal.json" -or
            -not (Test-Path -LiteralPath $journalPath -PathType Leaf) -or
            -not (Split-Path -Parent $workRoot).Equals(
                $updatesRoot,
                [StringComparison]::OrdinalIgnoreCase
            )
        ) {
            throw "Recovery journal is not a direct update-transaction journal."
        }
        $journal = Get-Content -LiteralPath $journalPath -Raw | ConvertFrom-Json
        Assert-ExactKeys -Object $journal -Label "update recovery journal" -Keys @(
            "schema", "product", "phase", "updated_utc", "root",
            "staged_root", "operations", "error"
        )
        if (
            [int]$journal.schema -ne 1 -or
            [string]$journal.product -cne $product -or
            [string]$journal.root -cne $rootPath -or
            [string]$journal.phase -notin @(
                "validated", "applying", "rolling-back"
            )
        ) {
            throw "Recovery journal identity or phase is invalid."
        }
        $stagePath = Assert-PathUnderRoot `
            -Path ([string]$journal.staged_root) `
            -AllowedRoot $workRoot
        if (-not ($journal.operations -is [Array])) {
            throw "Recovery journal operations must be an array."
        }
        $journalOperations = @($journal.operations)
        if (@($journalOperations | Where-Object { $null -eq $_ }).Count -gt 0) {
            throw "Recovery journal contains a null operation."
        }
        if ($journalOperations.Count -gt $maxJournalOperations) {
            throw "Recovery journal contains too many operations."
        }
        if (
            [string]$journal.phase -in @("applying", "rolling-back") -and
            $journalOperations.Count -eq 0
        ) { throw "Active recovery journal contains no rollback operations." }
        $seenOperationPaths = New-Object 'Collections.Generic.HashSet[string]' (
            [StringComparer]::OrdinalIgnoreCase
        )
        foreach ($operation in $journalOperations) {
            $operationPath = Assert-RollbackOperation -Operation $operation
            if (-not $seenOperationPaths.Add($operationPath)) {
                throw "Recovery journal repeats a managed path: $operationPath"
            }
            $operations.Add($operation)
        }
        if (Test-PrivatePythonActive) {
            throw "FrameMend is active; interrupted update cannot be rolled back."
        }
        $lockStream = [IO.File]::Open(
            $lockPath,
            [IO.FileMode]::OpenOrCreate,
            [IO.FileAccess]::ReadWrite,
            [IO.FileShare]::None
        )
        Write-Journal -Phase "rolling-back" -ErrorMessage ([string]$journal.error)
        for ($index = $operations.Count - 1; $index -ge 0; $index--) {
            Restore-Operation -Operation $operations[$index]
        }
        Write-Journal -Phase "rolled-back" -ErrorMessage ([string]$journal.error)
        Write-UpdateLog -Outcome "recovery-complete" -Message "Interrupted update rolled back."
        Write-Host "Interrupted FrameMend update was rolled back." -ForegroundColor Yellow
        exit 0
    } catch {
        Write-UpdateLog -Outcome "recovery-failed" -Message $_.Exception.Message
        Write-Warning (
            "Interrupted FrameMend update recovery failed: " +
            "$($_.Exception.Message) [$($_.ScriptStackTrace)]"
        )
        exit 1
    } finally {
        if ($null -ne $lockStream) {
            $lockStream.Dispose()
            try {
                Remove-Item -LiteralPath $lockPath -Force -ErrorAction SilentlyContinue
            } catch {}
        }
    }
}

try {
    Assert-PathUnderRoot -Path $dataRoot -AllowedRoot $rootPath | Out-Null
    Assert-PathUnderRoot -Path $updatesRoot -AllowedRoot $dataRoot | Out-Null
    Assert-PathUnderRoot -Path $stagePath -AllowedRoot $updatesRoot | Out-Null
    Assert-PathUnderRoot -Path $workRoot -AllowedRoot $updatesRoot | Out-Null
    Assert-PathUnderRoot -Path $stagePath -AllowedRoot $workRoot | Out-Null
    if (-not (Split-Path -Parent $workRoot).Equals(
        $updatesRoot,
        [StringComparison]::OrdinalIgnoreCase
    )) {
        throw "TransactionRoot must be directly below user_data\updates."
    }
    if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
        throw "Staged update manifest is missing."
    }
    if (-not (Test-Path -LiteralPath $launcherPath -PathType Leaf)) {
        throw "Staged launcher.dat is missing."
    }

    Wait-ForLauncherExit
    Enter-RootMutex
    try {
        $privatePythonActive = Test-PrivatePythonActive
    } catch {
        $suppressRelaunch = $true
        throw
    }
    if ($privatePythonActive) {
        $suppressRelaunch = $true
        throw "Another FrameMend process is using this portable installation."
    }
    New-Item -ItemType Directory -Path $updatesRoot -Force | Out-Null
    try {
        $lockStream = [IO.File]::Open(
            $lockPath,
            [IO.FileMode]::OpenOrCreate,
            [IO.FileAccess]::ReadWrite,
            [IO.FileShare]::None
        )
    } catch {
        $suppressRelaunch = $true
        throw
    }
    $lockStream.SetLength(0)
    $lockBytes = [Text.Encoding]::UTF8.GetBytes("$PID`n")
    $lockStream.Write($lockBytes, 0, $lockBytes.Length)
    $lockStream.Flush()

    $manifestBytes = [IO.File]::ReadAllBytes($manifestPath)
    $manifest = [Text.Encoding]::UTF8.GetString($manifestBytes) | ConvertFrom-Json
    $launcher = Get-Content -LiteralPath $launcherPath -Raw | ConvertFrom-Json
    Assert-ExactKeys -Object $manifest -Label "staged UPDATE_MANIFEST.json" -Keys @(
        "schema", "product", "version", "release_tag", "source_commit",
        "archive_root", "minimum_updater_schema", "files", "delete"
    )
    Assert-ExactKeys -Object $launcher -Label "staged launcher.dat" -Keys @(
        "schema", "product", "application_version", "release_tag",
        "source_commit", "updater_schema", "update_manifest_sha256"
    )
    if (
        [int]$manifest.schema -ne 1 -or
        [int]$manifest.minimum_updater_schema -ne $updaterSchema -or
        [string]$manifest.product -cne $product -or
        [string]$manifest.archive_root -cne $expectedArchiveRoot -or
        (Split-Path -Leaf $stagePath) -cne $expectedArchiveRoot -or
        [int]$launcher.schema -ne 1 -or
        [int]$launcher.updater_schema -ne $updaterSchema -or
        [string]$launcher.product -cne $product -or
        [string]$launcher.application_version -cne [string]$manifest.version -or
        [string]$launcher.release_tag -cne [string]$manifest.release_tag -or
        [string]$launcher.source_commit -cne [string]$manifest.source_commit
    ) {
        throw "Staged update metadata has the wrong product, schema, or archive root."
    }
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $manifestSha = ([BitConverter]::ToString(
            $sha.ComputeHash($manifestBytes)
        )).Replace("-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
    }
    if ([string]$launcher.update_manifest_sha256 -cne $manifestSha) {
        throw "Staged launcher.dat no longer matches UPDATE_MANIFEST.json."
    }

    $newManaged = New-Object 'Collections.Generic.Dictionary[string,object]' (
        [StringComparer]::OrdinalIgnoreCase
    )
    foreach ($record in @($manifest.files)) {
        $relative = Assert-SafeRelativePath -Path ([string]$record.path)
        if ($relative -in @("UPDATE_MANIFEST.json", "launcher.dat")) {
            throw "Cyclic metadata path found in files: $relative"
        }
        if (Test-PrivateRelativePath -Path $relative) {
            throw "Staged update attempts to manage private state: $relative"
        }
        if ($newManaged.ContainsKey($relative)) {
            throw "Duplicate managed file: $relative"
        }
        $source = Assert-PathUnderRoot `
            -Path (Join-Path $stagePath $relative.Replace("/", "\")) `
            -AllowedRoot $stagePath
        if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
            throw "Staged managed file is missing: $relative"
        }
        $sourceItem = Get-Item -LiteralPath $source
        $sourceHash = Get-Sha256Hex -Path $source
        if (
            $sourceItem.Length -ne [long]$record.size -or
            $sourceHash -ne ([string]$record.sha256).ToLowerInvariant()
        ) {
            throw "Staged managed file failed revalidation: $relative"
        }
        $newManaged.Add($relative, $record)
    }

    $launcherFiles = New-Object 'Collections.Generic.HashSet[string]' (
        [StringComparer]::OrdinalIgnoreCase
    )
    foreach ($path in @(
        "run.bat",
        "framemend-cli.bat",
        "scripts/portable/launch_windows.ps1",
        "scripts/portable/launch_cli_windows.ps1",
        "scripts/portable/check_update_windows.ps1",
        "scripts/portable/apply_update_windows.ps1"
    )) {
        if (-not $newManaged.ContainsKey($path)) {
            throw "Required launcher is not managed: $path"
        }
        [void]$launcherFiles.Add($path)
    }

    $oldManaged = New-Object 'Collections.Generic.HashSet[string]' (
        [StringComparer]::OrdinalIgnoreCase
    )
    $oldManifestPath = Join-Path $rootPath "UPDATE_MANIFEST.json"
    $oldLauncherPath = Join-Path $rootPath "launcher.dat"
    if (
        -not (Test-Path -LiteralPath $oldManifestPath -PathType Leaf) -or
        -not (Test-Path -LiteralPath $oldLauncherPath -PathType Leaf)
    ) {
        throw "Installed ownership metadata is missing; use a manual update."
    }
    try {
        $oldManifestBytes = [IO.File]::ReadAllBytes($oldManifestPath)
        $oldManifest = [Text.Encoding]::UTF8.GetString($oldManifestBytes) |
            ConvertFrom-Json
        $oldLauncher = Get-Content -LiteralPath $oldLauncherPath -Raw |
            ConvertFrom-Json
        Assert-ExactKeys `
            -Object $oldManifest -Label "installed UPDATE_MANIFEST.json" -Keys @(
                "schema", "product", "version", "release_tag", "source_commit",
                "archive_root", "minimum_updater_schema", "files", "delete"
            )
        Assert-ExactKeys -Object $oldLauncher -Label "installed launcher.dat" -Keys @(
            "schema", "product", "application_version", "release_tag",
            "source_commit", "updater_schema", "update_manifest_sha256"
        )
        $oldSha = [Security.Cryptography.SHA256]::Create()
        try {
            $oldManifestSha = ([BitConverter]::ToString(
                $oldSha.ComputeHash($oldManifestBytes)
            )).Replace("-", "").ToLowerInvariant()
        } finally { $oldSha.Dispose() }
        if (
            [int]$oldManifest.schema -ne 1 -or
            [int]$oldManifest.minimum_updater_schema -lt 1 -or
            [int]$oldManifest.minimum_updater_schema -gt $updaterSchema -or
            [string]$oldManifest.product -cne $product -or
            [int]$oldLauncher.schema -ne 1 -or
            [int]$oldLauncher.updater_schema -lt
                [int]$oldManifest.minimum_updater_schema -or
            [int]$oldLauncher.updater_schema -gt $updaterSchema -or
            [string]$oldLauncher.product -cne $product -or
            [string]$oldLauncher.application_version -cne [string]$oldManifest.version -or
            [string]$oldLauncher.release_tag -cne [string]$oldManifest.release_tag -or
            [string]$oldLauncher.source_commit -cne [string]$oldManifest.source_commit -or
            [string]$oldLauncher.update_manifest_sha256 -cne $oldManifestSha
        ) {
            throw "Installed ownership metadata is invalid."
        }
        foreach ($oldRecord in @($oldManifest.files)) {
            $oldRelative = Assert-SafeRelativePath -Path ([string]$oldRecord.path)
            if (
                $oldRelative -in @("UPDATE_MANIFEST.json", "launcher.dat") -or
                (Test-PrivateRelativePath -Path $oldRelative)
            ) {
                throw "Installed manifest manages a protected path: $oldRelative"
            }
            if (-not $oldManaged.Add($oldRelative)) {
                throw "Installed manifest has a duplicate path: $oldRelative"
            }
            $oldDestination = Assert-PathUnderRoot `
                -Path (Join-Path $rootPath $oldRelative.Replace("/", "\")) `
                -AllowedRoot $rootPath
            if (-not (Test-Path -LiteralPath $oldDestination -PathType Leaf)) {
                throw "Installed managed file is missing: $oldRelative"
            }
            $oldSize = [long]$oldRecord.size
            $oldExpectedSha = [string]$oldRecord.sha256
            if (
                $oldSize -lt 0 -or
                $oldExpectedSha -notmatch '^[a-fA-F0-9]{64}$' -or
                (Get-Item -LiteralPath $oldDestination).Length -ne $oldSize -or
                (Get-Sha256Hex -Path $oldDestination) -ne
                    $oldExpectedSha.ToLowerInvariant()
            ) {
                throw "Installed managed file was locally modified: $oldRelative"
            }
        }
    } catch {
        throw "Installed ownership metadata is invalid; use a manual update. $_"
    }

    foreach ($relative in $newManaged.Keys) {
        $destination = Join-Path $rootPath $relative.Replace("/", "\")
        if (
            (Test-Path -LiteralPath $destination -PathType Leaf) -and
            -not $oldManaged.Contains($relative)
        ) {
            throw "Refusing to overwrite an unknown local file: $relative"
        }
    }
    foreach ($rawDeletion in @($manifest.delete)) {
        $deletion = Assert-SafeRelativePath -Path ([string]$rawDeletion)
        if (
            $deletion -in @("UPDATE_MANIFEST.json", "launcher.dat") -or
            (Test-PrivateRelativePath -Path $deletion) -or
            -not $oldManaged.Contains($deletion)
        ) {
            throw "Refusing an unowned deletion path: $deletion"
        }
    }

    New-Item -ItemType Directory -Path $backupRoot -Force | Out-Null
    Write-Journal -Phase "validated"

    $ordinaryPaths = @(
        $newManaged.Keys |
            Where-Object { -not $launcherFiles.Contains($_) } |
            Sort-Object
    )
    foreach ($relative in $ordinaryPaths) {
        Install-FileAtomically `
            -RelativePath $relative `
            -SourcePath (Join-Path $stagePath $relative.Replace("/", "\"))
    }

    foreach ($oldRelative in @($oldManaged | Sort-Object)) {
        if (-not $newManaged.ContainsKey($oldRelative)) {
            Remove-StaleManagedFile -RelativePath $oldRelative
        }
    }

    # Commit metadata and launcher scripts at the end of the transaction. The
    # version marker launcher.dat is deliberately the final installed file.
    Install-FileAtomically `
        -RelativePath "UPDATE_MANIFEST.json" `
        -SourcePath $manifestPath
    $lateLaunchers = @(
        $launcherFiles |
            Where-Object { $_ -ne "launcher.dat" } |
            Sort-Object
    )
    foreach ($relative in $lateLaunchers) {
        if (-not $newManaged.ContainsKey($relative)) {
            throw "Declared launcher is not a managed file: $relative"
        }
        Install-FileAtomically `
            -RelativePath $relative `
            -SourcePath (Join-Path $stagePath $relative.Replace("/", "\"))
    }
    Install-FileAtomically -RelativePath "launcher.dat" -SourcePath $launcherPath
    $applied = $true
    Write-Journal -Phase "applied"
    Write-UpdateLog -Outcome "apply-complete" -Message "Verified portable update installed."
    Write-Host "FrameMend update installed successfully." -ForegroundColor Green
} catch {
    $failure = $_.Exception.Message
    Write-UpdateLog -Outcome "apply-failed" -Message $failure
    Write-Warning "FrameMend update failed: $failure [$($_.ScriptStackTrace)]"
    if ($operations.Count -gt 0) {
        try {
            Write-Journal -Phase "rolling-back" -ErrorMessage $failure
            for ($index = $operations.Count - 1; $index -ge 0; $index--) {
                Restore-Operation -Operation $operations[$index]
            }
            $rollbackSucceeded = $true
            Write-Journal -Phase "rolled-back" -ErrorMessage $failure
            Write-Host "The previous FrameMend files were restored." -ForegroundColor Yellow
        } catch {
            Write-UpdateLog -Outcome "rollback-failed" -Message $_.Exception.Message
            Write-Warning "Automatic rollback also failed: $($_.Exception.Message)"
            try {
                Write-Journal `
                    -Phase "rollback-failed" `
                    -ErrorMessage ($failure + " | rollback: " + $_.Exception.Message)
            } catch {}
        }
    }
} finally {
    if ($null -ne $lockStream) {
        $lockStream.Dispose()
        try { Remove-Item -LiteralPath $lockPath -Force -ErrorAction SilentlyContinue } catch {}
    }
    if ($rootMutexOwned -and $null -ne $rootMutex) {
        try { $rootMutex.ReleaseMutex() } catch {}
    }
    if ($null -ne $rootMutex) { $rootMutex.Dispose() }
}

if (
    -not $suppressRelaunch -and
    ($applied -or $rollbackSucceeded -or $operations.Count -eq 0)
) {
    try {
        Start-FrameMend
    } catch {
        Write-UpdateLog -Outcome "relaunch-failed" -Message $_.Exception.Message
        Write-Warning "Could not reopen FrameMend automatically: $($_.Exception.Message)"
        Write-Host "Double-click run.bat to start it manually." -ForegroundColor Yellow
    }
}
if (-not $applied) {
    Write-Host "Press Enter to close this update window."
    try { [void](Read-Host) } catch {}
    exit 1
}
exit 0
