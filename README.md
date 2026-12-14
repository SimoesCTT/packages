# SimoesCTT packages

Americo Simoes' central, author-published package repository. GitHub Actions
builds RPMs from the specs in [`specs/`](specs/) and DEBs from
[`deb/packages.json`](deb/packages.json), generates `createrepo` + apt
metadata, and publishes dnf/zypper and apt repositories to GitHub Pages:

**https://simoesctt.github.io/packages/** — RPM base URL
`https://simoesctt.github.io/packages/rpm/`, apt base URL
`https://simoesctt.github.io/packages/deb/`

This replaces Copr/OBS for these projects: no distro build service, no
distro gatekeepers — this repo needs nobody's permission.

## Install

### Fedora / RHEL-family (dnf)

```sh
sudo curl -o /etc/yum.repos.d/simoesctt.repo \
  https://simoesctt.github.io/packages/simoesctt.repo
sudo dnf install ferrilint unic tesseract-ctt
```

[`simoesctt.repo`](simoesctt.repo) contains:

```ini
[simoesctt]
name=SimoesCTT packages (author-published, source-available)
baseurl=https://simoesctt.github.io/packages/rpm/
enabled=1
gpgcheck=1
repo_gpgcheck=1
gpgkey=https://simoesctt.github.io/packages/RPM-GPG-KEY-simoesctt
```

### openSUSE (zypper)

```sh
sudo zypper addrepo -f https://simoesctt.github.io/packages/rpm/ simoesctt
sudo zypper refresh
sudo zypper install ferrilint unic tesseract-ctt
```

RPMs are built in a Fedora container. Most install cleanly on openSUSE too;
dependency names can differ for a few (notably `retro-audio-engine`, which
requires `game-music-emu`/`alsa-lib` under Fedora names).

### Debian / Ubuntu (apt)

```sh
sudo install -d -m 0755 /etc/apt/keyrings
sudo curl -o /etc/apt/keyrings/simoesctt.gpg \
  https://simoesctt.github.io/packages/deb/simoesctt-archive-keyring.gpg
sudo curl -o /etc/apt/sources.list.d/simoesctt.list \
  https://simoesctt.github.io/packages/simoesctt.list
sudo apt update
sudo apt install ferrilint unic tesseract-ctt
```

[`simoesctt.list`](simoesctt.list) contains:

```
deb [signed-by=/etc/apt/keyrings/simoesctt.gpg] https://simoesctt.github.io/packages/deb stable main
```

DEBs are built on Ubuntu (amd64; header/crate packages are `arch: all`).
Most install cleanly on Debian too; dependency names can differ for a few
(notably `retro-audio-engine`: `libasound2t64 | libasound2`, `libgme0`).
Package names match the RPM names, except `thelevel-rs` ships as
`thelevel-rs` (crate source under `/usr/share/cargo/registry/`) and
`phase-forge` is a single DEB including its crate sources.

## Packages

| Package | Version | Upstream | What it is |
|---|---|---|---|
| ferrilint | 0.1.0 | [ferrilint](https://github.com/SimoesCTT/ferrilint) | Pure-Rust RPM spec/CPIO/ELF security auditor |
| unic | 3.0.1 | [UniC](https://github.com/SimoesCTT/UniC) | Pure-Rust compiler for the Uni language, 7 back ends |
| tesseract-ctt | 0.6.1 | [Tesseract-CTT-Rust](https://github.com/SimoesCTT/Tesseract-CTT-Rust) | Evidence-driven SQL-injection verification scanner (authorized targets only) |
| constantine | 0.9.4 | [Constantine-Rust-Platform](https://github.com/SimoesCTT/Constantine-Rust-Platform) | Pure-Rust robotics platform; ships `constantine-runtime` |
| copperlist | 0.1.7 | [copperlist](https://github.com/SimoesCTT/copperlist) | Copper-style trigger-list sequencer for the i915 BLT ring (headers) |
| the-level | 0.1.0 | [the-level](https://github.com/SimoesCTT/the-level) | Zero-copy CPU/GPU shared memory + async 2D engine for i915 (headers) |
| reach | 0.1.0 | [reach](https://github.com/SimoesCTT/reach) | Cached reachability query for DMA-BUF buffers on i915 (headers) |
| rust-thelevel-devel | 0.1.0 | [thelevel-rs](https://github.com/SimoesCTT/thelevel-rs) | CPU/GPU shared-memory model in Rust (crate devel package) |
| drm-vblank-monitor | 0.1.0 | [drm-vblank-monitor](https://github.com/SimoesCTT/drm-vblank-monitor) | DRM vblank monitoring tool |
| phase-forge | 0.1.0 | [phase-forge](https://github.com/SimoesCTT/phase-forge) | Phase-domain ML/telemetry in Rust (+ `rust-phase-*-devel`) |
| chronos-pulse | 0.1.0 | [chronos-pulse](https://github.com/SimoesCTT/chronos-pulse) | Pure-Rust phase-space system telemetry daemon and TUI |
| retro-audio-engine | 0.1.0 | [retro-audio-engine](https://github.com/SimoesCTT/retro-audio-engine) | Rust retro sound-chip emulator workspace (+ `-tests`) |

## Licence — read this

Source-available, **not open source**. Every package is under Americo's
custom **Source-Available Licence 1.0**:

- **Individuals may use the software freely, including on Linux**, and may
  modify and redistribute it under the included licence.
- **Linux distributions — including Fedora, Copr and openSUSE — must obtain
  the author's prior written permission** before packaging or
  redistributing this software or derivatives.
- This repository is published by the author himself; author publication
  grants **no** distro redistribution rights.

Tesseract CTT's bundled reference C code stays GPL-2.0-or-later;
vendored/third-party material keeps its own terms. See
[LICENSING.md](LICENSING.md).

## Signing: GPG-signed

Every RPM, the RPM repository metadata (`repomd.xml`), and the apt
repository metadata (`InRelease` + `Release.gpg`) are GPG-signed with the
author's repo-signing key:

- **Americo Simoes &lt;amexsimoes@gmail.com&gt;** (RSA-4096, sign-only,
  no expiry)
- Fingerprint: `DDFF 045D EC97 2C14 B118 F5CE F3A0 A3EA B848 1841`
- Public key (armored): [`RPM-GPG-KEY-simoesctt`](RPM-GPG-KEY-simoesctt),
  also published at
  https://simoesctt.github.io/packages/RPM-GPG-KEY-simoesctt
- Apt keyring (dearmored):
  [`simoesctt-archive-keyring.gpg`](simoesctt-archive-keyring.gpg), also at
  https://simoesctt.github.io/packages/deb/simoesctt-archive-keyring.gpg

`simoesctt.repo` sets `gpgcheck=1` + `repo_gpgcheck=1` with the `gpgkey=`
URL above; `simoesctt.list` uses
`signed-by=/etc/apt/keyrings/simoesctt.gpg` (install the keyring first —
see the apt instructions above). Users who installed the earlier unsigned
`.repo`/`.list` files should re-download them.

The private key lives only in this repo's Actions secrets
(`GPG_PRIVATE_KEY` + `GPG_PASSPHRASE`); the workflow imports it on the
ephemeral runner, signs, and publishes the public key alongside the repo.
DEB packages themselves are not individually signed (standard apt practice
is signed metadata, which is what `InRelease` provides).

## How it builds

[`.github/workflows/build-repo.yml`](.github/workflows/build-repo.yml) runs
on push, on demand (`workflow_dispatch`), and weekly (Mondays 06:00 UTC) so
upstream changes flow in.

Design choice: **source tarballs are not committed to this repo.** The
vendored tarballs total well over 100 MB and would bloat every clone.
Instead, [`sources.json`](sources.json) is the manifest and
[`scripts/prepare-source.py`](scripts/prepare-source.py) does, per package:

1. shallow-clones the upstream SimoesCTT repo at HEAD;
2. vendors Rust dependencies fresh from `Cargo.lock` where the spec
   builds offline (committed `vendor/` trees upstream may be stale;
   the runner has network, the rpm build itself is offline) — and writes the `.cargo/config.toml` vendored-sources config
   for specs that don't write it in `%prep`;
3. strips `.git`, `.github`, committed `target/` build output and nested
   release archives;
4. creates the `Source0` (and `Source1` vendor) tarballs in exactly the
   layout each spec's `%prep` expects — most specs want a
   `<name>-<version>/` top directory, while `phase-forge` and
   `retro-audio-engine` use `%autosetup -c` and want files at the tarball
   root.

Each RPM builds in its own matrix job inside a `fedora:latest` container;
each DEB builds in its own matrix job on an Ubuntu runner
([`scripts/build-deb.py`](scripts/build-deb.py) mirrors the spec
`%build`/`%install`/`%files` from [`deb/packages.json`](deb/packages.json),
ships upstream `LICENSE` as the Debian copyright file, and
[`scripts/apt-metadata.py`](scripts/apt-metadata.py) generates the apt
`Packages`/`Release` metadata). **One package failing never blocks the
others**: the publish job always runs, publishes whatever built (RPM and
DEB), and its step summary lists which packages are missing from that
publish. Check the Actions tab for per-package logs.

Build notes / honest limits:

- Specs are the author's existing specs (originally prepped for OBS/Copr);
  some `BuildRequires` use openSUSE names, so the workflow installs one
  Fedora dependency superset and runs `rpmbuild --nodeps`.
- `rpmbuild --nocheck`: several `%check` sections need a GPU render node
  (`/dev/dri/renderD128`) that CI doesn't have. Upstream CI runs the test
  suites; this repo verifies compilation and packaging.
- Versions are pinned in the specs + `sources.json` and must be bumped
  together when upstream releases; sources are cloned at HEAD, so a version
  bump upstream without a spec bump still builds under the pinned version
  number. Bump both.
- Three specs diverge minimally from the OBS prep, each marked with a
  comment at the top of the spec: `chronos-pulse`/`drm-vblank-monitor`
  `%doc` trimmed (no README/LICENSING.md upstream at HEAD — worth adding
  upstream), and `retro-audio-engine` URL corrected to the real repo name.

## Next steps

- **arm64 DEBs/RPMs** — currently amd64/x86_64 only.
- Add `README.md`/`LICENSING.md` to `chronos-pulse` and
  `drm-vblank-monitor` upstream and restore their `%doc` lines.
- Optionally pin upstream commits/tags in `sources.json` for reproducible
  builds instead of tracking HEAD.
