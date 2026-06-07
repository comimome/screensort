from __future__ import annotations

import shutil
from pathlib import Path


def move_file(src: Path, output_dir: Path, subfolder: str, new_name: str) -> Path:
    """Move src to output_dir/subfolder/new_name, creating dirs as needed.

    If the destination already exists, appends a counter suffix.
    """
    dest_dir = output_dir / subfolder
    dest_dir.mkdir(parents=True, exist_ok=True)

    dest = dest_dir / new_name
    if dest.exists():
        stem = Path(new_name).stem
        ext = Path(new_name).suffix
        counter = 1
        while dest.exists():
            dest = dest_dir / f"{stem}_{counter}{ext}"
            counter += 1

    shutil.move(str(src), dest)
    return dest
