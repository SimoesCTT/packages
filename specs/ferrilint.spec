Name:           ferrilint
Version:        0.1.0
Release:        0
Summary:        Pure-Rust RPM spec, CPIO and ELF security auditor
License:        LicenseRef-FerriLint-Source-Available-1.0
Group:          Development/Tools/Other
URL:            https://github.com/SimoesCTT/ferrilint
Source0:        %{name}-%{version}.tar.xz
BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc

%description
ferrilint audits RPM spec files and ELF hardening in pure Rust with zero FFI: spec auditing, CPIO walking, ELF checks (PIE, RELRO, NX, RPATH/RUNPATH), TOML policy rules, parallel scanning and JSON/SARIF reporting.

Licence: source-available, not open source. Individuals may use, modify and redistribute under the included licence. Linux distributions (including Fedora, Copr and openSUSE) must obtain the author's prior written permission before packaging or redistributing this software or derivatives; this OBS package is published by the author.

%prep
%autosetup -p1

%build
export CARGO_HOME=%{_builddir}/.cargo-home
cargo build --release --offline --locked

%install
install -Dm 0755 target/release/ferrilint %{buildroot}%{_bindir}/ferrilint
install -Dm 0644 ferrilint.toml %{buildroot}%{_sysconfdir}/ferrilint.toml

%check
# Upstream test suite is run in upstream CI; OBS build verifies compilation.

%files
%license LICENSE
%doc README.md CHANGELOG.md LICENSING.md
%{_bindir}/ferrilint
%config(noreplace) %{_sysconfdir}/ferrilint.toml

%changelog
* Tue Dec 15 2026 Americo Simoes <SimoesCTT> - 0.1.0-0
- Initial openSUSE Build Service package, published by the author
- Source-available licence: Linux distributions need prior written permission
