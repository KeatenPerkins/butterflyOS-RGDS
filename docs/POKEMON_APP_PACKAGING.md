# Downloadable Btools

Blink, Bdex and Bslap are being separated from OS updates. The RG DS implementation
is the first test target; the Flip download interface has not been ported yet.

## Interface

Tools remains the installed-tools grid. Its **Y — Add Tools** button opens a manager with
**Installed** and **Add Tools** tabs. Add Tools shows large rows with tool artwork,
descriptions and install/update status, and can refresh the catalog and add or
update an app. **L1** selects Installed; **R1** selects Add Tools. The bottom Back
button returns to Tools. Both tabs also support touch navigation. Installed downloads can be removed or rolled back. Close the
manager to refresh the Tools grid. Select a tool in Installed and choose **Remove Tool** to remove its entry and
downloaded app files. Saves, collections, settings and sprite caches remain in
place. Close the app and its web viewer before removing it.

The next RG DS image is optional-only: Blink, Bdex and Bslap are not preinstalled,
and Installed starts empty on a fresh card. Adding an app creates its normal
Tools entry. Existing downloaded installations remain on writable storage during
an OS update and are reconciled by startup sync. The current live test card still
has bundled copies from its older image; its removal marker disables those
fallbacks until the tool is re-added.

The shared tools feed is published at [ButterflyOS-Tools](https://github.com/KeatenPerkins/ButterflyOS-Tools).
The RG DS has verified its public HTTPS catalog, downloaded Blink 0.1.2 and run
the downloaded native save helper successfully. This publishes apps and source
only; the RG DS OS repository remains private and its image is not released.

## Hardware compatibility

A common source tree builds separate native packages for qualified platforms.
Matching CPU architecture alone is insufficient. Each catalog variant declares:

- Platform IDs and executable architecture.
- OS app API version and required runtime/storage capabilities.
- Compressed and unpacked sizes and the archive SHA-256.

Native packages cannot use wildcard hardware qualification. An unknown platform
is rejected. A future device needs an OS profile, suitable native builds, and
hardware testing before its variant is added. The profile supplies single/dual
screen layout, window geometry, confirm/cancel mapping, and stable OS launch
integration. The current adapter expects the ButterflyOS/ROCKNIX storage contract;
it is not yet an OnionOS or Android installer.

Each app archive includes its Python code, artwork, save parser and licenses.
Bslap also includes its dedicated native link runtimes. Common code is copied
into each self-contained bundle initially, avoiding a shared-runtime update that
could break another installed app. Normal gameplay RetroArch is not replaced.
Screen layout and link compatibility are independent of package version.

Catalog icons are fetched separately from the full app archive and are checked
against the signed catalog before display. Cached icons remain available offline.

## Bslap Gen 4 BananaDS preview

The private RG DS Plus test used [BananaDS](https://github.com/JorreFog/SuperDrastic/tree/main/bananads)
from the [BananaOS project](https://github.com/JorreFog/BananaLinux), with the
[melonDS](https://github.com/melonDS-emu/melonDS) core and ENet local wireless.
A Platinum trade, save persistence, and a linked battle passed between an
RG DS Plus and a PC using disposable saves. The preview is separate from
the released Bslap download.

| Component | Revision used in the test |
| --- | --- |
| BananaDS | `5ecd2f7be5014dfbd7e134b6feed11d956c3adfc` |
| melonDS | `906e9ebb27da8c6a715cd7abab4abfe8a8d29427` |

For a Bslap release that includes this backend:

- Credit JorreFog and the BananaOS/BananaDS contributors for BananaDS, and
  the melonDS contributors for the emulator core, in the GitHub tool docs and
  release notes.
- Include the BananaDS and melonDS license texts, copyright notices, and
  notices for any other bundled libraries in the downloadable package.
- Publish corresponding source for the exact binary alongside the download,
  including the BananaDS patch series, ButterflyOS changes, and the build
  scripts and flags for the LAN-enabled build. Links to the upstream
  revisions document provenance. The published source must also cover our
  changes.
- Limit the preview backend to the RG DS Plus package. The player supplies
  their own ROM and save. The release artifact contains emulator and launcher
  code.

## Integrity, updates and data

An Ed25519 public key in the image verifies the catalog. Archives then undergo
SHA-256, per-file, identity, platform and API checks. Production URLs require
HTTPS. Catalog sequence numbers prevent replay of an older verified catalog;
expiry checks require a reasonably correct device clock. Installed apps launch
offline without requiring a live catalog.

Downloads stage on writable storage and become active through an atomic state
file only after verification. The current and previous downloaded bundles are
retained. A failed download leaves the active version unchanged. An app or its
web viewer must close before updating or removal. Running processes hold a lock,
including when launched through the web-viewer service.

Installed code lives under `/storage/.config/butterflyos/apps/store/`. Saves,
Bdex collections, sprite caches and settings retain their existing paths outside
that directory. Removal only removes downloaded code. Rollback restores code,
not user data; future incompatible database migrations will require an explicit
backup/migration policy before such an update is offered.

## Cross-device release testing

When preparing B-tools updates for either the Miyoo Flip or RG DS Plus, check
that the Bslap packages intended to link still advertise compatible profiles.
Check the package actually offered to each device. The app version alone
does not establish link compatibility. Validate each platform's binary hashes
and compare the RetroArch netplay and emulator link revisions and patches
before qualifying a shared profile.

For changes to Bslap or its shared launch and link code, test Flip ↔ Flip,
RG DS Plus ↔ RG DS Plus, and Flip ↔ RG DS Plus. Test both host directions on
the mixed pairing. Check discovery, trade and battle in Gen 1, 2, and 3, and
Time Capsule trading between Gen 1 and 2. Save and reopen both games to
confirm persistence. Use disposable saves to check disconnect behavior and
verify the pre-session backups can restore both devices. Record the tested
package versions, profiles, device pairing, and any untested cases.

## Link compatibility

Local manifests still verify every native backend file. Peer compatibility uses
explicit qualified protocol/runtime combinations rather than requiring different
CPU builds to have identical hashes. Live Flip ↔ RG DS tests passed Gen 1 trades,
Gen 2 trades and battles, and Gen 3 tests across several game families. This does
not establish compatibility with untested devices or arbitrary core builds.
Bslap turns Wi-Fi power saving off for the link session and restores the prior
setting afterwards when it changed it.

## Build and release workflow

`tools/btools/package.py` builds one app archive from canonical app source and an
audited staging root containing the device's native binaries. It relocates
packaged helpers and backend manifests while leaving user-data paths unchanged.
The package includes a per-file manifest and produces separate catalog metadata.

`tools/btools/catalog.py` combines app variants into a signed catalog. It does not
upload anything or change repository visibility. All platform variants of one
app release must have the same app version. Keep signing keys outside source
control; `.config/btools-signing/` is ignored and the private key is mode 0600.
Retain an offline recovery copy before publishing a production trust key.

The RG DS OS repository remains private. Public app assets and corresponding
source are hosted separately at `KeatenPerkins/ButterflyOS-Tools`.

The production catalog URL is:
`https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/latest/download/catalog.json`

The image and live development installer now use that URL with HTTPS required;
no personal GitHub token is present on the handheld. The first release is
`btools-20261120.1`, app version `0.1.2`, catalog sequence `4`, with RG DS variants
only. Each artifact URL is pinned to that release tag. The signing public key
is in the OS; the private key stays local and ignored. Catalog validity is 90
days, so maintainers must publish refreshed signed metadata before expiry.

For future releases, stage all assets in a draft, then locate the draft through
the authenticated releases list or release ID. GitHub may not resolve a draft
through the tag endpoint until publication. Compare the complete uploaded asset
list, sizes and GitHub SHA-256 digests with the local release plan before
publishing. Do not publish after a verification command fails. Test the final
latest-catalog URL and a real device download without authentication.

## RG DS handoff and Flip port

The fresh RG DS optional-only image (build 20261120T164018Z) passed the
image audit and was flashed with a matching full readback hash. On that image,
selecting an install initially crashed EmulationStation. The frontend now closes
the confirmation or management dialog before starting the operation. The user
confirmed a live install worked after the fix.

The latest live frontend on the RG DS is the single-page **Y Manage Tools**
manager. It shows each tool once and offers a direct confirmation for new
installs. The user confirmed the simpler layout. The live frontend and theme
overrides last until reboot. Green Installed status and the performance change
are in source only: cached catalog reads, signature verification, icon checksums
and refresh run in a worker, and the menu lays out the rows once per refresh.
Build and test those changes when RG DS work resumes.

Next, port Manage Tools to the clean Flip checkout on `butterflyOS-main`.
Keep the current Flip tools accessible while qualifying the optional install
path. Prepare explicit Miyoo Flip package variants, including the appropriate
native link backends, and add them alongside the RG DS variants in the shared
signed catalog. The published feed currently serves RG DS variants.

Before adopting the shared flow on Flip, check install progress, update and
removal, data preservation and offline launches. Repeat Flip-to-RG DS links
with both devices running the downloaded Bslap packages.

## Optional-only build verification

The image depends on the installer and shared OS libraries, not the Pokémon app
package or Bslap-specific runtime packages. The shared Bdex web service is inert
until the app and its viewer configuration exist. `tools/check_optional_tools.py`
checks the completed image staging tree for accidental app binaries, launchers,
backend cores, bundled configuration or default menu entries; the RG DS build
wrapper runs that check before declaring a build successful. The separate native
app package recipes remain available for creating downloadable artifacts.

## PokéDaisy RG DS Plus

PokéDaisy is an optional RG DS Plus tool. In **Tools → Manage Tools**, select
**PokéDaisy** and confirm installation or update. It uses separate saves and
settings in `/storage/.config/pokedaisy` and searches the normal GB, GBC, GBA,
and DS ROM folders. The GB, GBC, and GBA companion runs on the lower panel.
The Miyoo Flip has no compatible package variant.

The ButterflyOS package version `1.6.101` identifies our build of upstream
PokéDaisy v1.6.1. [The pinned patch and build instructions](../tools/btools/patches/README.md)
document the runtime revisions. From a staging directory containing the rebuilt
ARM64 launcher and GB/GBC and GBA cores, run:

```sh
python3 tools/btools/prepare_pokedaisy.py --version 1.6.101   --runtime-dir <native-runtime-directory> --output <new-package-directory>
```

The packager validates the pinned release checksum, source revision, ELF headers
and archive paths. It retains the upstream DS core and license notices and adds
the ButterflyOS icon for both Tools and Manage Tools. Use `catalog.py --previous`
with the current signed production catalog and its adjacent signature to retain
the existing tools and platform variants in the next feed release.
