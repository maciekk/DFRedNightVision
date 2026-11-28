#!/usr/bin/env python3
"""Build and package an installable DFRedNightVision release (Python 3.9+)."""

import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
MOD_NAME = "DFRedNightVision"
RUNTIME_FILES = ("DFRedNightVision.dll", "ModInfo.xml")
DOC_FILES = ("README.md", "LICENSE")


def release_version(root):
    version = ET.parse(root / "ModInfo.xml").getroot().find("Version").attrib["value"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:\.\d+)?", version):
        raise ValueError("ModInfo.xml must contain a three- or four-part numeric version")
    return version


def package(root, output, destination):
    version = release_version(root)
    files = [(output / name, f"{MOD_NAME}/{name}") for name in RUNTIME_FILES]
    files += [(root / name, f"{MOD_NAME}/{name}") for name in DOC_FILES]
    for path, _ in files:
        if not path.is_file():
            raise FileNotFoundError(f"Required release file is missing: {path}")
    if (output / "ModInfo.xml").read_bytes() != (root / "ModInfo.xml").read_bytes():
        raise ValueError("Build output is stale: ModInfo.xml")

    destination.mkdir(parents=True, exist_ok=True)
    archive = destination / f"{MOD_NAME}-v{version}.zip"
    # Use an allowlist: never bundle proprietary references or stale build files.
    with tempfile.TemporaryDirectory(dir=destination) as temporary:
        staged = Path(temporary) / archive.name
        with ZipFile(staged, "w", compression=ZIP_DEFLATED) as bundle:
            for path, name in files:
                bundle.write(path, name)
        with ZipFile(staged) as bundle:
            if bundle.testzip() is not None:
                raise ValueError("ZIP integrity check failed")
        staged.replace(archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum = archive.with_suffix(".zip.sha256")
    checksum.write_text(f"{digest}  {archive.name}\n")
    return archive, checksum


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-dir", help="Game installation directory")
    parser.add_argument("--game-managed-dir", help="Override the game's managed assemblies directory")
    args = parser.parse_args()
    if not args.game_dir and not args.game_managed_dir:
        parser.error("provide --game-dir or --game-managed-dir")

    release_version(ROOT)
    command = ["dotnet", "build", str(ROOT / "DFRedNightVision.csproj"), "-c", "Release"]
    for property_name, value in (
        ("GameDir", args.game_dir),
        ("GameManagedDir", args.game_managed_dir),
    ):
        if value:
            command.append(f"-p:{property_name}={Path(value).expanduser().resolve()}")
    subprocess.run(command, cwd=ROOT, check=True)
    archive, checksum = package(ROOT, ROOT / "bin/Release/net48", ROOT / "dist")
    print(f"Created {archive}")
    print(f"SHA-256: {checksum}")


if __name__ == "__main__":
    main()
