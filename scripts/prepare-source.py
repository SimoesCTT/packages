#!/usr/bin/env python3
"""Prepare Source0/Source1 tarballs for one package from its upstream repo.

Usage: prepare-source.py <package-name> --out <SOURCES dir>

Design (see README): source tarballs are NOT committed to this repo (the
vendored ones total >100 MB). Instead the workflow clones each upstream
SimoesCTT repo at HEAD, vendors Rust dependencies where the spec builds
offline (reusing a committed vendor/ tree when upstream ships one), and
creates tarballs in exactly the layout each spec's %prep expects.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Top-level entries never shipped in a source tarball: VCS/CI metadata,
# build output committed upstream, and nested release archives.
EXCLUDE_TOP = {".git", ".github", "target"}
EXCLUDE_SUFFIXES = (".tar.xz", ".tar.gz", ".tgz", ".zip")


def run(cmd, cwd=None):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(os.path.join(ROOT, "sources.json")) as f:
        manifest = json.load(f)["packages"]
    entry = next((p for p in manifest if p["name"] == args.package), None)
    if entry is None:
        sys.exit(f"unknown package {args.package!r} (not in sources.json)")

    os.makedirs(args.out, exist_ok=True)
    work = tempfile.mkdtemp(prefix="pkg-src-")
    clone = os.path.join(work, "clone")
    url = f"https://github.com/SimoesCTT/{entry['repo']}.git"
    run(["git", "clone", "--depth", "1", url, clone])

    # Record the exact upstream commit in the build log.
    head = subprocess.check_output(
        ["git", "-C", clone, "rev-parse", "HEAD"], text=True).strip()
    print(f"upstream {entry['repo']} HEAD = {head}")

    for name in list(os.listdir(clone)):
        path = os.path.join(clone, name)
        if name in EXCLUDE_TOP or name.endswith(EXCLUDE_SUFFIXES) \
                or name.startswith("%{"):
            print(f"excluding {name}")
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)

    vendor_mode = entry["vendor"]
    if vendor_mode in ("inside", "source1"):
        if not os.path.exists(os.path.join(clone, "Cargo.lock")):
            run(["cargo", "generate-lockfile"], cwd=clone)
        # Always vendor fresh from Cargo.lock: committed vendor/ trees
        # upstream may be stale or incomplete, which breaks --offline
        # builds. The Actions runner has network; the rpm build is offline.
        vendor_path = os.path.join(clone, "vendor")
        if os.path.isdir(vendor_path):
            shutil.rmtree(vendor_path)
        run(["cargo", "vendor", "vendor"], cwd=clone)
        if vendor_mode == "inside":
            # Point cargo at the vendored sources. Some specs also write
            # this in %prep; writing it here covers the ones that don't.
            cfg_dir = os.path.join(clone, ".cargo")
            os.makedirs(cfg_dir, exist_ok=True)
            with open(os.path.join(cfg_dir, "config.toml"), "w") as f:
                f.write('[source.crates-io]\n'
                        'replace-with = "vendored-sources"\n\n'
                        '[source.vendored-sources]\n'
                        'directory = "vendor"\n')

    if vendor_mode == "source1":
        # Ship vendor/ as Source1 (top-level vendor/ in its own tarball),
        # keep it out of Source0. %cargo_prep in the spec wires it up.
        vendor_dir = os.path.join(work, "vendor")
        shutil.move(os.path.join(clone, "vendor"), vendor_dir)
        dest = os.path.join(args.out, entry["source1"])
        with tarfile.open(dest, "w:xz") as tar:
            tar.add(vendor_dir, arcname="vendor")
        print(f"wrote {dest}")

    dest = os.path.join(args.out, entry["source0"])
    with tarfile.open(dest, "w:xz") as tar:
        if entry["style"] == "topdir":
            tar.add(clone, arcname=entry["srcdir"])
        else:  # flat: spec uses %autosetup -c, files at tarball root
            for name in sorted(os.listdir(clone)):
                tar.add(os.path.join(clone, name), arcname=name)
    print(f"wrote {dest} ({os.path.getsize(dest)} bytes)")


if __name__ == "__main__":
    main()
