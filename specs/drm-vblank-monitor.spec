# packages repo: %doc removed (no README.md/LICENSING.md upstream at HEAD)
Name:           drm-vblank-monitor
Version:        0.1.0
Release:        0
Summary:        DRM vblank monitoring tool

License:        LicenseRef-DRM-VBlank-Monitor-Source-Available-1.0
URL:            https://github.com/SimoesCTT/drm-vblank-monitor
Source0:        drm-vblank-monitor-%{version}.tar.xz

BuildRequires:  cargo >= 1.70
BuildRequires:  rustc >= 1.70
BuildRequires:  libdrm-devel

%description
DRM vblank monitoring tool for Linux systems.


Source-available licence: Linux distributions must obtain the author's
prior written permission to package or redistribute this software.
This package is published by the author; see LICENSING.md.

%prep
%autosetup -n drm-vblank-monitor-%{version} -p1

# Setup cargo config for vendored dependencies
mkdir -p .cargo
cat > .cargo/config.toml << 'CONFIG'
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
CONFIG

%build
cargo build --release --offline

%install
install -d %{buildroot}%{_bindir}
install -m 0755 target/release/drm-vblank-monitor %{buildroot}%{_bindir}/drm-vblank-monitor

%files
%{_bindir}/drm-vblank-monitor
%license LICENSE
# packages repo: upstream has no README.md/LICENSING.md at HEAD; restore %doc when added

%changelog
* Wed Nov 18 2026 Americo Simoes <amexsimoes@gmail.com> - 0.1.0-1
- Initial package with vendored dependencies
