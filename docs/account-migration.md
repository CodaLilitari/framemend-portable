# Moving FrameMend to the Coda publication account

The source publication destination is
[CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
Andrei's author credit,
copyright, profile and commit history remain intact, along with Coda Lilitari's
collaboration credit and the original SoraWatermarkCleaner attribution.

**v0.1.1 is the separately versioned account-migration package.** Its tag is
`windows-cuda-v0.1.1`; its lean assets are
`FrameMend-Portable-Windows-CUDA-v0.1.1.zip` and the adjacent `.zip.sha256`.
It retains the short `FM` folder. Historical tags are not moved or relabeled.

On 2026-09-27, the maintainer reported restrictions on both GitHub accounts.
Authenticated repository/release access does not establish public availability.
A 404 alone does not establish deletion or a private repository. Verify the
actual release and checksum; these links do not promise anonymous access.
A verified local package remains usable when a GitHub update check fails.

## Existing installations

An existing Andrei package still queries the repository recorded inside that
package. If that repository is unavailable, its unauthenticated updater cannot
discover the new account or automatically migrate to it. An update-check
failure does not by itself prevent the existing installed application from
being used.

1. Finish or stop active processing and close FrameMend.
2. Obtain the v0.1.1 lean ZIP and SHA-256 sidecar from the
   [canonical release page](https://github.com/CodaLilitari/framemend-portable/releases)
   or your own verified local build. Compare `Get-FileHash` output with the
   sidecar before extracting:

   ```powershell
   Get-FileHash .\FrameMend-Portable-Windows-CUDA-v0.1.1.zip -Algorithm SHA256
   Get-Content .\FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256
   ```

3. Preserve the old installation as rollback. Extract into a separate short
   folder such as `C:\FM2`, or move the inactive old `C:\FM` to a backup
   location first and then extract the new `FM` at `C:\`. Do not extract over
   an old installation.
4. Run `framemend-cli.bat --version` and confirm `0.1.1`. Run `run.bat` for
   the Web UI. The launcher checks/bootstrap-installs the pinned runtime;
   model and NVIDIA terms still apply.
5. Leave source videos and finished outputs where they are; select the same
   source files from the new app without moving them. Do not merge private
   Python/FFmpeg runtimes, caches, update transactions or pending recovery
   state into the fresh installation. Keep the old app for its pending state
   or output history if needed.

Do not retarget just one script inside an old installation or relabel an old
ZIP as a new Coda build. Repository identity is checked across the Python
updater, PowerShell checker, build record and generated package metadata.
Partial replacement creates an inconsistent installation and bypassing those
checks is not a migration procedure.

## Future updates and release checks

New packages target only `CodaLilitari/framemend-portable`. Maintainers must
build from a clean tagged commit and generate manifests/digests from the final
bytes. The
release must satisfy the existing immutable-release policy and exact-origin,
asset-name, digest, size and package-identity checks. Copying tags or uploading
an unchanged historical ZIP does not satisfy this step.

Update prompts still default to No; offline/failed checks continue into the
installed application. Restrictions must be resolved through GitHub, not by
substituting another account or weakening updater checks.

This change does not alter model/runtime licenses or authorize redistribution
of developer-local FullOffline data. See [the license scope](../LICENSE_SCOPE.md)
and [third-party notices](../THIRD_PARTY_NOTICES.md).
