# Moving FrameMend to the Coda publication account

The source publication destination is
[CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
Andrei Pemberton's original repository is now private. Andrei's author credit,
copyright, profile and commit history remain intact, along with Coda Lilitari's
collaboration credit and the original SoraWatermarkCleaner attribution.

**A new Coda portable package has not yet been released.** This source change
updates the application updater, Windows update checker and packaging metadata
together. It does not create a downloadable distribution. The v0.1.0 package
names and evidence retained elsewhere in the documentation describe the
previous baseline, not a newly rebuilt Coda release.

## Existing installations

An existing Andrei package still queries the repository recorded inside that
package. Once that repository is private, its unauthenticated updater cannot
discover the new public account or automatically migrate to it. An update-check
failure does not by itself prevent the existing installed application from
being used.

When a separately versioned Coda starter package is published, its
[release page](https://github.com/CodaLilitari/framemend-portable/releases) must
provide the exact ZIP and SHA-256 evidence. Verify the release before downloading,
extract it into a separate folder, and follow that release's migration
instructions while preserving the old installation and personal data. No
destination asset URL is promised by this document.

Do not retarget just one script inside an old installation or relabel an old
ZIP as a new Coda build. Repository identity is checked across the Python
updater, PowerShell checker, build record and generated package metadata.
Partial replacement creates an inconsistent installation and bypassing those
checks is not a migration procedure.

## Release preparation still required

Before offering an automatic update, maintainers must assign a new coherent
release version, build the starter package through the established packaging
process, and generate its manifests and digests from the final bytes. The
release must satisfy the existing immutable-release policy and exact-origin,
asset-name, digest, size and package-identity checks. Copying tags or uploading
an unchanged historical ZIP does not satisfy this step.

This change does not alter model/runtime licenses or authorize redistribution
of developer-local FullOffline data. See [the license scope](../LICENSE_SCOPE.md)
and [third-party notices](../THIRD_PARTY_NOTICES.md).
