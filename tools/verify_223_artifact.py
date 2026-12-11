#!/usr/bin/env python3
"""Read-only verification and extraction of the 2.2.3 documentation artifact.

Never overlays an installed Geeklog site. Extracts into a new, dedicated
directory for preliminary HTTP/browser testing. Standard library only.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

PREFIXES = ("public_html/docs/", "public_html/admin/plugins/recaptcha/docs/")
CORE = "81f7032e98083fe5dd4ea6a95911f3112e1499f9"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(archive, manifest, checksum):
    if sha(archive.read_bytes()) != checksum.lower():
        raise ValueError("Archive SHA-256 mismatch")
    if manifest.get("core_sha") != CORE:
        raise ValueError("Unexpected candidate Core revision")
    expected = manifest["files"]
    required = {
        "public_html/docs/english/config.html",
        "public_html/docs/english/xmlsitemap.html",
        "public_html/docs/english/reference-2.2.3/index.html",
        "public_html/docs/english/reference-2.2.3/search-index.json",
        "public_html/admin/plugins/recaptcha/docs/english/config.html",
    }
    if not required <= set(expected):
        raise ValueError("Missing essential documentation")
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError("ZIP and manifest inventories differ")
        for entry in z.infolist():
            name = entry.filename
            path = PurePosixPath(name)
            mode = (entry.external_attr >> 16) & 0o170000
            if (entry.is_dir() or path.is_absolute() or "\\" in name
                or any(p in ("", ".", "..") for p in name.split("/"))
                or not name.startswith(PREFIXES)
                or mode not in (0, stat.S_IFREG)):
                raise ValueError("Unsafe archive entry: " + name)
            if path.suffix.lower() in (".php", ".phtml", ".phar", ".cgi", ".exe", ".sh"):
                raise ValueError("Unexpected executable: " + name)
            if sha(z.read(entry)) != expected[name]:
                raise ValueError("File digest mismatch: " + name)
        for name, digest in manifest["preserved_core_help"].items():
            if expected.get(name) != digest:
                raise ValueError("Preservation mismatch: " + name)
        for name, item in manifest["reviewed_english_help"].items():
            if expected.get(name) != item["after"]:
                raise ValueError("Reviewed help digest mismatch: " + name)
    return len(expected)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("artifact", type=Path, help="Extracted GitHub artifact directory")
    p.add_argument("--extract", type=Path, help="New empty destination; must not exist")
    args = p.parse_args()
    directory = args.artifact
    archive = directory / "geeklog-2.2.3-embedded-preview.zip"
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    checks = dict((name, digest) for digest, name in (line.split() for line in (directory / "SHA256SUMS").read_text().splitlines() if line.strip()))
    count = verify(archive, manifest, checks[archive.name])
    print(f"PASS: {count} files, archive and manifest SHA-256 verified")
    print("Core:", manifest["core_sha"])
    print("Documentation:", manifest["documentation_sha"])
    if args.extract:
        dest = args.extract.expanduser()
        dest.mkdir(parents=True, exist_ok=False)
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                target = dest / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as f:
                    f.write(z.read(name))
        print("Extracted:", dest)
        print("Serve locally: python3 -m http.server 8093 --bind 127.0.0.1 --directory", dest / "public_html")
        print("Open: http://127.0.0.1:8093/docs/english/reference-2.2.3/index.html")
    print("No live site changed; browser and Geeklog runtime tests remain required.")

if __name__ == "__main__":
    main()
