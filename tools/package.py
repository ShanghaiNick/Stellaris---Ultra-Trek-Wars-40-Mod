"""Check the mod folder is ready for the Steam Workshop and write dist/starhammer_<version>.zip.

    python tools/package.py

Uploading is done by hand in the Stellaris launcher (docs/WORKSHOP_UPLOAD.md); this only checks and zips.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "mod"
ALLOWED = {".txt", ".yml", ".csv", ".dds", ".gfx", ".gui", ".mod", ".png"}


def main() -> int:
    problems: list[str] = []
    desc = (MOD / "descriptor.mod").read_text(encoding="utf-8")
    fields = dict(re.findall(r'^(\w+)="([^"]*)"', desc, re.M))
    for need in ("name", "version", "supported_version", "picture"):
        if need not in fields:
            problems.append(f"descriptor.mod has no {need}")
    if "path=" in desc:
        problems.append("descriptor.mod must not contain path= (that belongs in the launcher's .mod file)")
    thumb = MOD / fields.get("picture", "thumbnail.png")
    if not thumb.exists():
        problems.append(f"{thumb.name} is missing")
    elif thumb.stat().st_size >= 1_000_000:
        problems.append(f"{thumb.name} is {thumb.stat().st_size} bytes; Steam wants under 1 MB")

    files = sorted(p for p in MOD.rglob("*") if p.is_file())
    for p in files:
        if p.suffix.lower() not in ALLOWED:
            problems.append(f"unexpected file type: {p.relative_to(MOD)}")
        if p.suffix.lower() in {".txt", ".gui", ".gfx"} and not pdx.check_balanced(pdx.read_text(p)):
            problems.append(f"unbalanced brackets: {p.relative_to(MOD)}")
    for p in MOD.rglob("*.yml"):
        if not p.read_bytes().startswith(b"\xef\xbb\xbf"):
            problems.append(f"localisation file without a UTF-8 BOM: {p.relative_to(MOD)}")
    text = "\n".join(pdx.read_text(p) for p in files if p.suffix.lower() in {".gui", ".gfx"})
    for tex in re.findall(r'texturefile\s*=\s*"([^"]+)"', text, re.I):
        if "starhammer" in tex or "sisyphus" in tex:
            if not (MOD / tex).exists():
                problems.append(f"sprite points at a missing texture: {tex}")

    size = sum(p.stat().st_size for p in files)
    print(f"{fields.get('name')} {fields.get('version')} for {fields.get('supported_version')}: "
          f"{len(files)} files, {size / 1e6:.1f} MB")
    if problems:
        print("NOT READY:")
        for line in problems:
            print("  -", line)
        return 1

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / f"starhammer_{fields['version']}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, Path("starhammer") / p.relative_to(MOD))
    print("checks passed; wrote", out, f"({out.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
