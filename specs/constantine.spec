Name:           constantine
Version:        0.9.4
Release:        0
Summary:        Pure-Rust robotics platform: LiDAR, occupancy, ICP, A* planning
License:        LicenseRef-Constantine-Source-Available-1.0
Group:          Development/Tools/Other
URL:            https://github.com/SimoesCTT/Constantine-Rust-Platform
Source0:        %{name}-%{version}.tar.xz
BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc

%description
Constantine is a 20-crate, mostly no_std pure-Rust robotics platform: LiDAR frames, voxel downsampling, 3D occupancy, dynamic-obstacle tracking, 6-DoF ICP, 3D A* planning, sensor heartbeat registry, CSV telemetry replay and a fail-closed command router. Integrated foundation, not production SLAM/autonomy. This package ships the constantine-runtime binary and documentation.

Licence: source-available, not open source. Individuals may use, modify and redistribute under the included licence. Linux distributions (including Fedora, Copr and openSUSE) must obtain the author's prior written permission before packaging or redistributing this software or derivatives; this OBS package is published by the author.

%prep
%autosetup -p1

%build
export CARGO_HOME=%{_builddir}/.cargo-home
cargo build --release --offline --locked

%install
install -Dm 0755 target/release/constantine-runtime %{buildroot}%{_bindir}/constantine-runtime

%check
# Upstream test suite is run in upstream CI; OBS build verifies compilation.

%files
%license LICENSE
%doc README.md CHANGELOG.md LICENSING.md
%{_bindir}/constantine-runtime

%changelog
* Tue Dec 15 2026 Americo Simoes <SimoesCTT> - 0.9.4-0
- Initial openSUSE Build Service package, published by the author
- Source-available licence: Linux distributions need prior written permission
