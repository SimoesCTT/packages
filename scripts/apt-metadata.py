#!/usr/bin/env python3
"""Generate apt repository metadata (Packages, Packages.gz, Release).

Usage: apt-metadata.py <deb-repo-root>
  Expects <root>/pool/main/*.deb; writes
  <root>/dists/stable/main/binary-amd64/Packages{,.gz} and
  <root>/dists/stable/Release.

Pure stdlib (parses the .deb ar archive + control.tar.*) so the publish
job can run it in the Fedora container without dpkg/apt tooling.
Arch-all packages are listed in binary-amd64 Packages, which apt accepts.
"""
import gzip
import hashlib
import io
import os
import sys
import tarfile
from datetime import datetime, timezone


def read_ar(path):
    """Yield (name, bytes) members of an ar archive (.deb container)."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"!<arch>\n", f"{path}: not a .deb (ar) file"
    offset = 8
    while offset + 60 <= len(data):
        header = data[offset:offset + 60]
        name = header[0:16].decode("ascii", "replace").strip()
        size = int(header[48:58].decode("ascii").strip())
        body = data[offset + 60:offset + 60 + size]
        yield name, body
        offset += 60 + size + (size % 2)


def control_fields(deb_path):
    for name, body in read_ar(deb_path):
        if name.startswith("control.tar"):
            mode = {"control.tar": "r:", "control.tar.gz": "r:gz",
                    "control.tar.xz": "r:xz", "control.tar.zst": "r:zst"}
            # dpkg-deb defaults to xz/gz depending on version; stdlib
            # handles gz/xz/bz2. zst would need external tools.
            with tarfile.open(fileobj=io.BytesIO(body),
                              mode=mode.get(name, "r:*")) as tar:
                member = next(m for m in tar.getmembers()
                              if os.path.basename(m.name) == "control")
                return tar.extractfile(member).read().decode("utf-8", "replace")
    raise SystemExit(f"{deb_path}: no control.tar member")


def main():
    root = sys.argv[1]
    pool = os.path.join(root, "pool", "main")
    debs = sorted(f for f in os.listdir(pool) if f.endswith(".deb")) \
        if os.path.isdir(pool) else []

    entries = []
    for name in debs:
        path = os.path.join(pool, name)
        data = open(path, "rb").read()
        fields = control_fields(path).strip()
        entries.append(
            f"{fields}\n"
            f"Filename: pool/main/{name}\n"
            f"Size: {len(data)}\n"
            f"MD5sum: {hashlib.md5(data).hexdigest()}\n"
            f"SHA1: {hashlib.sha1(data).hexdigest()}\n"
            f"SHA256: {hashlib.sha256(data).hexdigest()}\n"
        )
    packages = "\n".join(entries)
    if packages:
        packages += "\n"

    binary_dir = os.path.join(root, "dists", "stable", "main", "binary-amd64")
    os.makedirs(binary_dir, exist_ok=True)
    packages_path = os.path.join(binary_dir, "Packages")
    with open(packages_path, "w") as f:
        f.write(packages)
    with gzip.open(packages_path + ".gz", "wt") as f:
        f.write(packages)

    # Release with hashes of the index files (apt requires these).
    def hash_lines(algo):
        lines = []
        for rel in ("main/binary-amd64/Packages",
                    "main/binary-amd64/Packages.gz"):
            data = open(os.path.join(root, "dists", "stable", rel), "rb").read()
            digest = hashlib.new(algo, data).hexdigest()
            lines.append(f" {digest} {len(data):>16} {rel}")
        return lines

    date = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    release = [
        "Origin: SimoesCTT",
        "Label: SimoesCTT",
        "Suite: stable",
        "Codename: stable",
        f"Date: {date}",
        "Architectures: amd64 all",
        "Components: main",
        "Description: SimoesCTT packages (author-published, source-available)",
        "MD5Sum:",
        *hash_lines("md5"),
        "SHA1:",
        *hash_lines("sha1"),
        "SHA256:",
        *hash_lines("sha256"),
        "SHA512:",
        *hash_lines("sha512"),
    ]
    with open(os.path.join(root, "dists", "stable", "Release"), "w") as f:
        f.write("\n".join(release) + "\n")
    print(f"apt metadata: {len(debs)} .deb(s) indexed")
    for name in debs:
        print(f"  pool/main/{name}")


if __name__ == "__main__":
    main()
