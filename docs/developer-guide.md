# FrameMend source, Python, and Web interfaces

FrameMend Portable is an independent fork of
[linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner).
The supported v0.1.1 batch workflow lives in `framemend.pipeline`; the Web UI and
command line are adapters over that same service.

FrameMend was developed by **Andrei Pemberton**
([@andreipemberton](https://github.com/andreipemberton)) with
**Coda Lilitari**, the project's AI coding collaborator. The publication
account is now [CodaLilitari](https://github.com/CodaLilitari); original
author credit and copyright are unchanged.

> **v0.1.1 — account migration only:** the canonical repository is [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> The maintainer reports restrictions on both GitHub accounts. The links below identify intended release assets; they do not prove publication or public access.
> Existing packages do not switch accounts automatically. Use a verified ZIP in a fresh folder and retain the old installation; see [manual migration](account-migration.md). A locally supplied package can be installed without public GitHub access, but first-launch component downloads still need network access.
> Processing code and dependencies are unchanged. The v0.1.0 test evidence and RC.14 screenshots are historical; no new GPU test is claimed.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Technical license warning:** the current 20-component inventory records 9
> verified and 11 unverified entries. In particular, the detector-weight rights
> and the PCM weight used by DiffuEraser remain unresolved. The active E2FGVI
> adaptation also contains FuseFormer-derived source whose compared revision
> publishes no license. An acknowledgment
> records that you reviewed this warning; it is not permission, a license grant,
> or legal advice. Review [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) and
> [THIRD_PARTY_COMPONENTS.json](../THIRD_PARTY_COMPONENTS.json) before use or
> redistribution.

## Install from source

CPython 3.13.15 is the reproducible tested source baseline and the version in
`.python-version`. With [uv](https://docs.astral.sh/uv/) installed:

```powershell
git clone https://github.com/CodaLilitari/framemend-portable.git
cd framemend-portable
uv sync
```

The Windows portable distribution installs a private, pinned interpreter and
runtime instead. Portable users should not install packages over that runtime.
The project metadata continues to permit CPython 3.12 for separately managed
source installations, but 3.12 is not the Windows portable release baseline:
CPython 3.12.10 was the final upstream 3.12 release with official Windows
binaries, while the portable runtime is pinned and gated at 3.13.15.

The refreshed Windows lock resolves PyTorch 2.13.0+cu130, TorchVision
0.28.0+cu130, Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0,
and Requests 2.34.2. The bootstrap installs pip 26.2.1 separately from its
verified wheel. Diffusers 0.40.0 includes upstream validation of shard names
before any sharded-checkpoint file is opened; Transformers 5.14.1 remains at
the tested integration version. The
bootstrap pins retained stable FFmpeg `n8.1.2-34-g9b6c8969e0` from BtbN's
month-end release rather than a short-retention daily or mutable `latest`
asset.

The Diffusers update addresses the upstream path-traversal and arbitrary
out-of-directory read issue documented in
[Diffusers 0.40.0](https://github.com/huggingface/diffusers/releases/tag/v0.40.0)
and [PR #14182](https://github.com/huggingface/diffusers/pull/14182).
FrameMend's permitted model artifacts are additionally revision-pinned,
size-checked, and SHA-256-checked. That controlled model boundary is defense in
depth, not a substitute for the upstream loader fix.

## Web UI

Run the source Web UI without opening a browser:

```powershell
python -m framemend web
```

FrameMend prints the local URL. Add `--open-browser` only when you want it to
launch your default browser:

```powershell
python -m framemend web --open-browser
```

In a portable extraction, `run.bat` remains the browser-oriented launcher.
The Web UI binds to `127.0.0.1` by default.

Historically, RC.12 was the first updater-aware portable release, so RC.11 and
earlier could not discover it themselves. That transition required a manual
RC.12 installation; it is background context, not the current installation
instruction. Portable Web launches through `run.bat` show an opt-in prompt
that defaults to **No**. The source `framemend web` adapter and normal CLI
commands do not prompt for or apply portable updates. Offline or failed checks
continue into the installed application.

RC.14 introduced the one-time manual clean-install boundary because the
immutable RC.12/RC.13 checker cannot enumerate a multi-release GitHub response
and expects the old versioned archive root. Install stable v0.1.1 cleanly at
`C:\FM`, retain the prior
folder as rollback, and do not merge private runtimes, updater transactions,
caches, or pending recovery state into the new installation. Later automatic
updates use updater schema 2 and the permanent short archive root.

An automatic application update deliberately preserves the private `python/`
and `ffmpeg/` roots during the file transaction. On the reopened launch,
`bootstrap_windows.ps1 -CheckCurrent` performs a read-only, PowerShell-only
runtime-contract check before any private Python process. Runtime schema,
requirements SHA-256, Python/archive, pip/wheel, PyTorch, TorchVision, CUDA
wheel index, FFmpeg asset, embedded path order, and both app-local Microsoft
runtime identities must match. Exit code 10 means stale and causes a direct
staged `-Force` rebuild before normal preflight; exit code 0 means reuse. The
CLI help/version paths remain ahead of this check and therefore never bootstrap
or download dependencies. The portable lock is authoritative and intentionally
has no in-place dependency override. Developers who need alternate versions
must use a source installation with a separately managed environment.

Before the staged runtime is promoted, the bootstrap preserves a valid
32-character lowercase-hex `gradio/hash_seed.txt` from the existing private
runtime. This keeps legacy content-addressed Gradio uploads usable by the
narrow interrupted-batch recovery compatibility path. Missing seeds are not
invented, unsafe or malformed seed identities fail closed, and source path,
size, and content validation remain unchanged.

v0.1.1 retains the public roots `python/`, `models/`, `ffmpeg/`, and `user_data/`
stable while shortening generated internals. The updater validates incoming
payloads under `user_data/updates/<transaction>/p/FM`; the optional
DiffuEraser/ProPainter source runtime is flattened to `runtime/src` with
`.fm-src-*` atomic siblings; batch-state temporary files use `.fm-s-*`.
Generated outputs and Gradio uploads are fitted to a 220-UTF-16-unit Windows
budget. These are implementation paths, not user-managed folders.

## Command line

The supported portable command is:

```powershell
.\framemend-cli.bat --help
```

Source and installed-package equivalents are:

```powershell
python -m framemend --help
framemend --help
```

See the [complete CLI reference](cli-reference.md) for every supported
combination: watermark removal, either or both cleanup effects, upscaling,
combined stages, explicit outputs, batch directories, recovery, diagnostics,
model preparation, license inspection, and exit codes.

CLI help is deliberately lazy. It does not import Gradio, initialize CUDA,
load models, download files, or open a browser.

## Supported Python batch API

`framemend.pipeline` is the supported programmatic workflow. It owns ordering,
model lifetime, collision-safe naming, validation, cancellation, recovery,
diagnostics, failure continuation, and individual output publication.

### Watermark removal

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            cleaner="lama",
            accept_unresolved_licenses=True,
        ),
    )
)

for output in result.outputs:
    print(output)
```

The unresolved-license acknowledgment is mandatory while the detector-weight
rights remain unresolved. Temporal cleaners also require
`accept_noncommercial_terms=True`.

### Denoise, Deblur, and upscale without watermark removal

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=False,
            denoise_strength="low",
            deblur_strength="low",
            upscale_target="uhd",
            upscale_quality="high",
            codec="auto",
            accept_nvidia_terms=True,
        ),
    )
)
```

When enabled together, each frame follows:

```text
decode -> Denoise -> Deblur -> Upscale -> one download/encode
```

Denoise-first is a FrameMend engineering choice, not an NVIDIA-prescribed
ordering. Inspect advanced combined results for texture loss, halos, and
ringing. Cleanup-only processing preserves the source resolution.

### All stages

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("one.mp4"), Path("two.mp4")),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            cleaner="propainter",
            denoise_strength="low",
            deblur_strength="low",
            upscale_target="uhd",
            upscale_quality="high",
            codec="auto",
            accept_noncommercial_terms=True,
            accept_nvidia_terms=True,
            accept_unresolved_licenses=True,
        ),
    )
)
```

FrameMend publishes and retains each native `*_clean` master by default before
the NVIDIA stage. Set `preserve_clean_master=False` in `BatchSettings` to omit
that generated file only after the derivative validates and a fresh strong
validation proves that it remains unchanged. User-replaced or edited files are
never deleted. Failure, cancellation, or fatal NVIDIA setup surfaces the
retained validated clean fallback and keeps it recoverable; watermark-only jobs
always retain their sole output.
The NVIDIA worker performs its selected stages in memory and
creates one final derivative encode; it does not write a hidden lossy cleanup
intermediate.

Automatic names append compact stage tokens in processing order: `_clean`,
`_dn` (Denoise), `_db` (Deblur), and `_up` (Upscale), with
`_clean_dn_db_up` as the longest combination. New automatic batch directories
use `b_YYYYMMDD_HHMMSS_xxxxxx`. Existing recovery manifests keep their exact
recorded legacy paths and filenames.

### Progress and cancellation

Pass a callback to receive structured `BatchEvent` values, and provide a
`threading.Event` for cooperative cancellation:

```python
import threading
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

stop = threading.Event()


def report(event):
    print(event.kind, event.message, event.output_path or "")


result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            accept_unresolved_licenses=True,
        ),
        cancel_event=stop,
    ),
    event_callback=report,
)
```

### Recover an interrupted batch

Recovery restores the settings recorded in a schema-3 `batch_state.json`,
revalidates completed outputs, and retries only pending or interrupted work.
Schema-1 and schema-2 manifests remain loadable and upgrade atomically on their
next write after validation.
Terms are never silently reaccepted:

```python
from pathlib import Path

from framemend import recover_batch

result = recover_batch(
    Path("user_data/cli_outputs/b_example/batch_state.json"),
    accept_noncommercial_terms=True,
    accept_nvidia_terms=True,
    accept_unresolved_licenses=True,
)
```

Schema-1 manifests are migrated in place for data recovery. This does not
restore the removed `sorawm` Python or environment-variable APIs.

## Lower-level watermark engine

Advanced integrations can use `framemend.core.FrameMend` directly:

```python
from framemend.core import FrameMend
```

This lower-level engine does not provide the complete supported batch
contract. Callers are responsible for output naming, terms gates, recovery,
diagnostics, cancellation, model lifetime, and NVIDIA post-processing. New
applications should normally use `framemend.pipeline`.

### Unblend

`CleanerType.UNBLEND` does not follow the detect, mask, and inpaint path.
`framemend.cleaner.unblend_cleaner.UnblendCleaner` takes a whole clip and returns
its repaired YUV 4:2:0 frames, `None` for a clip without a mark, or raises
`UnblendRefusal`. `FrameMend` does not load the detector for it, and
`BatchSettings.uses_detector` tells adapters whether the unresolved-license
acknowledgment applies.

The modules in `framemend/cleaner/unblend` follow the order of the work:

- `profile.py` reads and verifies the installed mark profile
- `frames.py` holds the decoder's own planes in one buffer
- `locate.py` finds the mark and checks whose it is
- `restore.py` and `network.py` subtract it and repair codec damage
- `detail.py` borrows the finest texture from uncovered frames

A profile is a folder with `profile.json`, `mark.npz`, and
`weights.safetensors`. The manifest names the account, the geometry of the mark,
the supported frame sizes, and the size and SHA-256 of the other two files. Do
not commit a profile or add one to a release: the icon and product word are the
same on every account's mark, so publishing one account's measurement would hand
out most of everyone's. The tests draw an invented mark and need no profile.

Two properties are deliberate and covered by tests. The ownership check runs
before any pixel changes, and one foreign position is enough to refuse a clip.
`detail.py` starts a new `DISOpticalFlow` object whenever it has no starting
flow, because OpenCV (4.12 and 5.0) otherwise reuses the previous one and reads
out of bounds when the area has a different size.

## Clean namespace break

RC.9 intentionally has no `sorawm` import shim, `SoraWM` alias, or
`SORAWM_*` environment fallback. Active overrides use only:

- `FRAMEMEND_DATA_DIR`
- `FRAMEMEND_MODEL_DIR`
- `FRAMEMEND_GPU_TELEMETRY_SECONDS`
- other documented `FRAMEMEND_*` launcher/runtime variables

Historical upstream names remain only where needed for attribution,
provenance, changelog history, or recovery migration fixtures.

## Distribution boundary

Only the lean starter ZIP and its SHA-256 file are eligible public v0.1.1 release
assets. Their canonical names and links do not by themselves prove current
availability; verify the immutable release record and checksum on the Releases
page.
It excludes NVIDIA wheels, NVIDIA DLLs, model weights, the private Python
runtime, FFmpeg binaries, `user_data`, and developer-local FullOffline output.
Large components are downloaded only after the applicable terms and warnings
have been reviewed.

FullOffline assembly remains developer-local tooling and is not eligible for
CI or release upload while its corresponding-source, runtime-SBOM, Microsoft
DLL-rights, and model-license questions remain unresolved.

The public starter carries schema-6 `PORTABLE_BUILD.json`, strict schema-1
`UPDATE_MANIFEST.json`, and a manifest-bound `launcher.dat`. Automatic apply
requires one exact newer immutable GitHub release whose API-provided asset
SHA-256, canonical ZIP, internal managed-file inventory, version, tag, and
source commit all agree. Update ownership excludes `models/`, `python/`,
`ffmpeg/`, and `user_data/`; outputs and recovery state therefore remain
private and persistent. `launcher.dat` is committed last, after which the
portable Web launcher reopens FrameMend.
