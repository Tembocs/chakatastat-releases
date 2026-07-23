# ChakataStat — Releases

ChakataStat is a desktop application for statistical data analysis, built with
Flutter and powered by a native Rust engine.

This repository hosts **binary releases only**. ChakataStat is free to use, but
it is not open source — the source code lives in a private repository. Use this
repository to download the Linux `.deb` and to report bugs via
[Issues](../../issues).

## Where to get ChakataStat

| Platform | Channel |
|---|---|
| **Windows** | [Microsoft Store](https://apps.microsoft.com/detail/9MZNTHP2LF4S) — the only Windows channel; the Store handles signing and updates |
| **Linux (Snap)** | [Snap Store](https://snapcraft.io/chakatastat) — `snap install chakatastat`; sandboxed, auto-updating |
| **Linux (.deb)** | [Releases](../../releases) in this repository — a plain, unsandboxed package; verify and update manually |

## Installing the .deb

1. Go to [Releases](../../releases) and download
   `chakatastat_<version>_amd64.deb` from the latest release.
2. (Recommended) Verify the download — see [Verifying your download](#verifying-your-download).
3. Install it:

   ```sh
   sudo apt install ./chakatastat_<version>_amd64.deb
   ```

   (`apt install ./<file>` resolves the package's dependencies automatically;
   a plain `sudo dpkg -i` works too but may need a follow-up
   `sudo apt --fix-broken install` if a dependency is missing.)
4. Launch **ChakataStat** from your desktop environment's application menu,
   or run `chakatastat` from a terminal.

This is a plain `.deb`, not a Snap or Flatpak — no store account or sandboxing
involved. It installs under `/opt/chakatastat`.

### Requirements

- A Debian/Ubuntu-based distribution, 64-bit (x64).
- `libgtk-3-0`, `libblkid1` and `liblzma5` — declared as package dependencies,
  so `apt install ./<file>` pulls in anything missing automatically.

## Verifying your download

Every release ships a `SHA256SUMS.txt` covering that release's artifacts.
From a terminal, in the download's folder:

```sh
sha256sum chakatastat_<version>_amd64.deb
```

The printed hash must match the one in `SHA256SUMS.txt` for that file. If it
doesn't, delete the download and fetch it again from this repository only.

## Reporting problems

Open an [issue](../../issues/new) with:

- ChakataStat version (shown in Help → About, and in the file name),
- OS and version (e.g. Windows 11, or `lsb_release -d` on Linux),
- what you did, what you expected, and what happened (screenshots help).

## License

ChakataStat is **free to use, but proprietary**. You may download and use the
application free of charge. You may not redistribute, modify, reverse engineer,
or sell it. See [LICENSE.txt](LICENSE.txt) for the exact terms.

---

## Publishing a new release (maintainers)

Everything below is for maintainers; users can stop reading here.

Windows is **Microsoft Store-only** (the Store signs the MSIX at
certification; no direct-download Windows artifact is published here — this
decision is recorded in the source repo's
`docs/development/store-publishing.md`). macOS remains deferred. So a release
here carries the **Linux `.deb` only**, alongside `SHA256SUMS.txt`.

### Prerequisites

- [GitHub CLI](https://cli.github.com/) installed and authenticated
  (`gh auth status`; fix with `gh auth refresh -h github.com`).
- The private source repo's release procedure completed through its Linux
  leg (tests green, version bumped, packages built and smoke-tested) — see
  `docs/development/packaging-and-release.md` there.

### Release procedure

1. **In the private source repo** — build the `.deb` and checksums:

   ```sh
   dart run tool/cstool.dart package deb
   cd dist && sha256sum chakatastat_<version>_amd64.deb > SHA256SUMS.txt
   ```

2. **Smoke-test the package** — extract it and run the bundled smoke script
   against the packaged binary (`dpkg-deb -x`, then
   `--run packaging/smoke_test.cks`), confirming every analysis passes and
   the report's engine footer shows the new version.

3. **Publish** — from the source repo:

   ```sh
   gh release create v<version> --repo Tembocs/chakatastat-releases \
     --title "ChakataStat <version>" --notes-file <notes.md> \
     dist/chakatastat_<version>_amd64.deb dist/SHA256SUMS.txt
   ```

4. **Verify**: open the release page, download the `.deb` fresh, check its
   hash against `SHA256SUMS.txt`.

(`publish_release.py` is the retired zip-era publisher, kept only for
reference — the `gh release create` call above is the whole current flow.)

### Versioning & channels

- Tags are `v<major>.<minor>.<patch>` matching the source repo's
  `pubspec.yaml` version (the `+build` suffix is not part of the tag).
- Releases are stable; the same version ships to the Microsoft Store and the
  Snap Store from the same source tag.
