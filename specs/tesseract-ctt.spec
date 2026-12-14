Name:           tesseract-ctt
Version:        0.6.1
Release:        0
Summary:        Evidence-driven SQL-injection verification scanner for authorized targets
License:        LicenseRef-Tesseract-CTT-Source-Available-1.0 AND GPL-2.0-or-later
Group:          Development/Tools/Other
URL:            https://github.com/SimoesCTT/Tesseract-CTT-Rust
Source0:        %{name}-%{version}.tar.xz
BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc

%description
Tesseract CTT is a non-destructive SQL-injection verification scanner in Rust for explicitly authorized targets only: baseline sampling, database-error fingerprinting, Boolean differentials and JSON reports. Findings are candidates, not proof. The bundled reference C code under reference/original-c remains GPL-2.0-or-later.

Licence: source-available, not open source. Individuals may use, modify and redistribute under the included licence. Linux distributions (including Fedora, Copr and openSUSE) must obtain the author's prior written permission before packaging or redistributing this software or derivatives; this OBS package is published by the author.

%prep
%autosetup -p1

%build
export CARGO_HOME=%{_builddir}/.cargo-home
cargo build --release --offline --locked

%install
install -Dm 0755 target/release/tesseract %{buildroot}%{_bindir}/tesseract

%check
# Upstream test suite is run in upstream CI; OBS build verifies compilation.

%files
%license LICENSE
%doc README.md CHANGELOG.md LICENSING.md
%{_bindir}/tesseract

%changelog
* Tue Dec 15 2026 Americo Simoes <SimoesCTT> - 0.6.1-0
- Initial openSUSE Build Service package, published by the author
- Source-available licence: Linux distributions need prior written permission
