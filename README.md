# ChakataStat — Releases

ChakataStat is a desktop application for statistical data analysis, built with
Flutter and powered by a native Rust engine.

This repository hosts **binary releases only**. ChakataStat is free to use, but
it is not open source — the source code lives in a private repository. Use this
repository to download releases and to report bugs via
[Issues](../../issues).

> **Early-access notice:** releases marked *Pre-release* are early builds for
> volunteer testers. Expect rough edges, and please report anything odd.

## Download & install

### Windows

1. Go to [Releases](../../releases) and download
   `chakatastat-<version>-windows-x64.zip` from the latest release.
2. (Recommended) Verify the download — see [Verifying your download](#verifying-your-download).
3. Extract the zip anywhere you like (e.g. `C:\Apps\ChakataStat`). Keep the
   folder contents together — the `.exe` needs the DLLs and `data\` folder
   beside it.
4. Run `chakatastat.exe`.

#### "Windows protected your PC" (SmartScreen)

These builds are not yet code-signed, so Windows SmartScreen will warn the
first time you run the app. If you downloaded the zip from **this repository's
Releases page** and the checksum matches, click **More info → Run anyway**.

#### Requirements

- Windows 10/11, 64-bit (x64).
- Microsoft Visual C++ Redistributable 2015–2022 (x64). Most systems already
  have it; if the app fails to start complaining about `msvcp140.dll` or
  `vcruntime140.dll`, install it from
  <https://aka.ms/vs/17/release/vc_redist.x64.exe>.

### Linux (.deb)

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

#### Requirements

- A Debian/Ubuntu-based distribution, 64-bit (x64).
- `libgtk-3-0`, `libblkid1` and `liblzma5` — declared as package dependencies,
  so `apt install ./<file>` pulls in anything missing automatically.

## Verifying your download

Every release ships a `SHA256SUMS.txt` covering every platform's artifact in
that release.

**Windows** — in PowerShell, from your Downloads folder:

```powershell
Get-FileHash .\chakatastat-<version>-windows-x64.zip -Algorithm SHA256
```

**Linux** — from a terminal, in the download's folder:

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

### One-time setup

- This repository (`chakatastat-releases`) exists on GitHub with Issues
  enabled; this `README.md`, `publish_release.py`, and an end-user
  `LICENSE.txt` are committed to it.
  - **Note:** the private source repo's `LICENSE` is all-rights-reserved and
    grants no usage rights. `LICENSE.txt` here must be an *end-user* license:
    free of charge for personal/commercial use, no redistribution, no reverse
    engineering, no warranty.
- [GitHub CLI](https://cli.github.com/) installed and authenticated
  (`gh auth status`; fix with `gh auth refresh -h github.com`).
- Python 3.9+ on PATH.

### Release procedure

1. **In the private source repo** — bump `version:` in `pubspec.yaml`
   (e.g. `0.5.0+6`), commit, and build + zip:

   ```powershell
   dart run tool/cstool.dart build --release
   ```

   Zip the whole bundle `build\windows\x64\runner\Release\` as
   `chakatastat-<version>-windows-x64.zip` (the packaging script in the source
   repo does this and drops it in `dist\chakatastat-releases\`).

2. **Smoke-test the zip** on a clean machine or fresh folder: extract, run,
   open a dataset, run one analysis, close.

3. **In this repository** — copy the zip here (or pass its path) and run:

   ```powershell
   python publish_release.py chakatastat-0.5.0-windows-x64.zip --notes-file NOTES.md
   ```

   The script derives the version from the file name, writes
   `SHA256SUMS.txt`, creates tag `v<version>` with a GitHub Release marked
   *Pre-release*, and uploads both files. Pass `--stable` once releases
   graduate from early access. Run with `--help` for all options.

4. **Verify**: open the release page, download the zip fresh, check its hash
   against `SHA256SUMS.txt`, and confirm the app runs.

### Versioning & channels

- Tags are `v<major>.<minor>.<patch>` matching `pubspec.yaml`'s version
  (the `+build` suffix is not part of the tag).
- While in early access, every release is a *Pre-release*. Store releases
  (MSIX / Microsoft Store) will come later from the same version line.
