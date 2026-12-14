#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Unpack a verified release and restore the layout used by the Blender scripts."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import zipfile
from download import verify, join

ROOT = Path(__file__).resolve().parents[1]
PACKS = {
    "studio": ("Huxin_Studio.zip", "WestLake/Huxin"),
    "render": ("Huxin_Render.zip", "Huxin_Render"),
    "westlake": ("WestLake_Project.zip", "WestLake"),
}


def prepare(project, downloads, output, use_sources=True):
    archive, subfolder = PACKS[project]
    target = output.resolve() / project
    if target.exists():
        raise FileExistsError(f"Choose a fresh output directory. Already exists: {target}")
    source = downloads / archive
    if project == "studio" and not source.exists():
        join(downloads)
    verify(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    layout = json.loads((ROOT / "tools/layout.json").read_text("utf-8"))
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        staging = Path(scratch).resolve()
        with zipfile.ZipFile(source) as package:
            for item in package.infolist():
                if staging not in (staging / item.filename).resolve().parents:
                    raise ValueError(item.filename)
                package.extract(item, staging)
        base = staging / subfolder
        changes = []
        if use_sources:
            for name, (kind, relative_path) in layout.items():
                if project == "render":
                    if kind != "studio" or not relative_path.startswith("master/"):
                        continue
                    relative_path = relative_path[len("master/"):]
                    if not (base / relative_path).is_file():
                        continue
                elif kind != project:
                    continue
                src = (ROOT / name).resolve()
                dst = (base / relative_path).resolve()
                if ROOT not in src.parents or base not in dst.parents or not dst.is_file():
                    raise ValueError(name)
                if src.read_bytes() != dst.read_bytes():
                    shutil.copyfile(src, dst)
                    changes.append(name)
        if changes:
            print("Working files changed from the archive. Original checksums apply only to the release:", *changes, sep="\n")
        # Move a child directory so TemporaryDirectory can remove its own empty root.
        inner = Path(subfolder).parts[0]
        (staging / inner).rename(target)
    result = target / Path(*Path(subfolder).parts[1:])
    print("Project:", result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=PACKS)
    parser.add_argument("--dir", type=Path, default=Path("downloads"))
    parser.add_argument("--out", type=Path, default=Path("workspace"))
    parser.add_argument("--original", action="store_true", help="Keep the exact release sources")
    arg = parser.parse_args()
    prepare(arg.project, arg.dir, arg.out, not arg.original)

