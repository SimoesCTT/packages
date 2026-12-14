#!/usr/bin/env python3
"""Build one .deb for a package in deb/packages.json.

Usage: build-deb.py <package-name> --source-dir <extracted upstream tree>
                     --out <dir for the .deb>

The workflow prepares the source tree with scripts/prepare-source.py
(same vendored tarballs the RPM build uses), extracts it, and calls this.
Licence handling mirrors the RPM specs: upstream LICENSE is shipped as
the Debian copyright file with a header naming the Source-Available
licence and the distro-permission restriction.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd, cwd=None, env=None):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def install_file(src, root, dest, mode):
    path = os.path.join(root, dest)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    shutil.copyfile(src, path)
    os.chmod(path, mode)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("--source-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    src = os.path.abspath(args.source_dir)
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)

    with open(os.path.join(ROOT, "deb", "packages.json")) as f:
        manifest = json.load(f)["packages"]
    entry = next((p for p in manifest if p["name"] == args.package), None)
    if entry is None:
        sys.exit(f"unknown package {args.package!r} (not in deb/packages.json)")

    if entry["build"] == "cargo":
        env = dict(os.environ)
        env.setdefault("CARGO_HOME", os.path.join(src, ".cargo-home"))
        run(["cargo", "build", "--release", "--offline"] + entry.get("cargo_args", []),
            cwd=src, env=env)

    root = os.path.join(out, f"{entry['deb']}-root")
    if os.path.isdir(root):
        shutil.rmtree(root)
    os.makedirs(root)

    for rel, dest in entry.get("binaries", []):
        path = os.path.join(src, rel)
        if not os.path.exists(path) and entry.get("binary_search"):
            # Workspace binaries can land in target/<profile>/deps etc.
            base = os.path.basename(rel)
            for dirpath, _dirs, files in os.walk(os.path.join(src, "target")):
                if base in files:
                    path = os.path.join(dirpath, base)
                    break
        if not os.path.exists(path):
            sys.exit(f"built binary not found: {rel}")
        install_file(path, root, dest, 0o755)

    for rel, dest in entry.get("extra_files", []):
        path = os.path.join(src, rel)
        if not os.path.exists(path):
            sys.exit(f"package file not found upstream: {rel}")
        install_file(path, root, dest, 0o644)

    for rel, dest, members in entry.get("crate_dirs", []):
        for member in members:
            path = os.path.join(src, rel, member)
            if not os.path.exists(path):
                sys.exit(f"crate member not found upstream: {rel}/{member}")
            target = os.path.join(root, dest, member)
            if os.path.isdir(path):
                shutil.copytree(path, target)
            else:
                os.makedirs(os.path.dirname(target), exist_ok=True)
                shutil.copyfile(path, target)

    # Docs + copyright (upstream LICENSE verbatim under a licence header).
    docdir = os.path.join("usr/share/doc", entry["deb"])
    for rel in entry.get("docs", []):
        path = os.path.join(src, rel)
        if os.path.exists(path):
            install_file(path, root, os.path.join(docdir, os.path.basename(rel)), 0o644)
        else:
            print(f"warning: doc {rel} missing upstream, skipping")
    licence_text = ""
    for cand in ("LICENSE", "LICENSE.md", "LICENCE"):
        path = os.path.join(src, cand)
        if os.path.exists(path):
            licence_text = open(path, encoding="utf-8", errors="replace").read()
            break
    copyright_text = (
        f"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n"
        f"Upstream-Name: {entry['deb']}\n"
        f"Source: {entry['homepage']}\n\n"
        f"Files: *\n"
        f"Copyright: Americo Simoes\n"
        f"Licence: {entry['licence']}\n"
        f" Source-available, not open source. Individuals may use this software\n"
        f" freely, including on Linux. Linux distributions (including Debian,\n"
        f" Ubuntu, Fedora, Copr and openSUSE) must obtain the author's prior\n"
        f" written permission before packaging or redistributing it. This\n"
        f" package is published by the author himself; author publication\n"
        f" grants no distro redistribution rights.\n\n"
        f"Full licence text (upstream LICENSE):\n\n{licence_text}\n"
    )
    cpath = os.path.join(root, docdir, "copyright")
    os.makedirs(os.path.dirname(cpath), exist_ok=True)
    with open(cpath, "w") as f:
        f.write(copyright_text)
    os.chmod(cpath, 0o644)

    # Installed-Size in KiB, as dpkg expects.
    total = 0
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            total += os.path.getsize(os.path.join(dirpath, name))
    installed_kib = max(1, (total + 1023) // 1024)

    debian_dir = os.path.join(root, "DEBIAN")
    os.makedirs(debian_dir)
    control = [
        f"Package: {entry['deb']}",
        f"Version: {entry['version']}-1",
        f"Architecture: {entry['arch']}",
        "Maintainer: Americo Simoes <amexsimoes@gmail.com>",
        f"Installed-Size: {installed_kib}",
    ]
    if entry.get("depends"):
        control.append(f"Depends: {entry['depends']}")
    control += [
        f"Section: {entry['section']}",
        "Priority: optional",
        f"Homepage: {entry['homepage']}",
        f"Description: {entry['summary']}",
        " Author-published package from the SimoesCTT packages repository",
        " (https://simoesctt.github.io/packages/). Source-available, not",
        " open source: individuals may use it freely, including on Linux;",
        " Linux distributions must obtain the author's prior written",
        " permission to package or redistribute it. See",
        f" /usr/share/doc/{entry['deb']}/copyright.",
    ]
    with open(os.path.join(debian_dir, "control"), "w") as f:
        f.write("\n".join(control) + "\n")
    if entry.get("conffiles"):
        with open(os.path.join(debian_dir, "conffiles"), "w") as f:
            f.write("\n".join(entry["conffiles"]) + "\n")

    # dpkg-deb rejects control/data dirs outside 0755-0775; normalize
    # regardless of the runner umask.
    for dirpath, _dirs, _files in os.walk(root):
        os.chmod(dirpath, 0o755)

    deb_name = f"{entry['deb']}_{entry['version']}-1_{entry['arch']}.deb"
    deb_path = os.path.join(out, deb_name)
    # -Zxz: dpkg-deb defaults to zstd, which scripts/apt-metadata.py
    # (stdlib-only, runs in the Fedora publish container) cannot parse.
    run(["dpkg-deb", "-Zxz", "--root-owner-group", "--build", root, deb_path])
    print(f"wrote {deb_path} ({os.path.getsize(deb_path)} bytes)")


if __name__ == "__main__":
    main()
