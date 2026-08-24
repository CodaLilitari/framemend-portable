# FrameMend Portable license scope

FrameMend Portable is an independent fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. The original root [`LICENSE`](LICENSE) is preserved unchanged,
and the upstream source provenance is pinned in
[`THIRD_PARTY_COMPONENTS.json`](THIRD_PARTY_COMPONENTS.json).

## What the root Apache-2.0 license covers

The root Apache-2.0 license applies to the upstream SoraWatermarkCleaner source
and FrameMend-authored modifications except where a file header, bundled
license, or third-party notice says otherwise. It does not remove the original
attribution, notice, or citation obligations.

## What it does not automatically cover

Apache-2.0 does not automatically apply to third-party source, model weights,
Python distributions, codecs, proprietary runtimes, or other downloaded
artifacts merely because FrameMend can install or invoke them. In particular:

- E2FGVI-HQ and its checkpoint remain under CC BY-NC 4.0, while portions of
  the shipped inference source also retain T2T-ViT Clear BSD, Focal
  Transformer MIT, CycleGAN/pix2pix BSD, and optical-flow visualization MIT
  notices. FuseFormer publishes no license at the compared revision, so that
  nested provenance remains unresolved.
- ProPainter source and weights remain under the non-commercial S-Lab terms;
  vendored RAFT and optical-flow files retain BSD-3-Clause and MIT terms. Exact
  modified vendored-source revision mapping remains unresolved.
- Stable Diffusion components retain their OpenRAIL or MIT terms.
- Ultralytics and ultralytics-thop declare AGPL-3.0; detector-weight rights are
  a separate unresolved question.
- NVIDIA VFX is proprietary and requires separate NVIDIA terms acceptance.
- FFmpeg, CPython, pip, Microsoft runtime files, Python dependencies, and model
  checkpoints retain their respective upstream terms and audit status.

Complete bundled texts and component-specific warnings are in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). The machine-readable source
of record is [`THIRD_PARTY_COMPONENTS.json`](THIRD_PARTY_COMPONENTS.json).

## Distribution boundary

The public release is the lean starter ZIP. It excludes downloaded model
weights, the private Python runtime, FFmpeg binaries, NVIDIA wheels and models,
Microsoft app-local runtime files, `user_data`, and developer-local FullOffline
payloads. User-initiated installation is gated by the relevant terms or
unresolved-license acknowledgment and exact artifact verification.

An acknowledgment records that a warning was shown. It does not create a
license, grant permission, or prove compliance. Free-of-charge distribution
does not waive license conditions or resolve unknown model-weight rights.

The dated release assessment is
[`docs/license-audit/windows-cuda-v0.1.0-rc.14.md`](docs/license-audit/windows-cuda-v0.1.0-rc.14.md).
It is a technical provenance and packaging audit, not legal advice.
