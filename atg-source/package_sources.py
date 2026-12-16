#!/usr/bin/env python3
"""Create the editable PDF source archive without scratch files or research PDFs."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
files = sorted(root.glob("*.tex"))
files += [root / name for name in ("README.md", "SOURCE_MANIFEST.json", "SOURCE_REVIEW.md", "CONTRIBUTING_NOTES.md")]
files += sorted((root / "chapters").glob("*.tex"))
files += sorted((root / "solutions").glob("*.tex"))
destination = root / "output/ATG_Lecture_Notes_Source.zip"
destination.parent.mkdir(exist_ok=True)
with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
    for path in files:
        archive.write(path, path.relative_to(root))
print(f"{destination}: {len(files)} files, {destination.stat().st_size} bytes")
