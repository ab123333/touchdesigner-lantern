"""Refresh checksums after intentionally saving a new distributable TD project."""
import hashlib
import json
from pathlib import Path


def main():
    base = Path(__file__).resolve().parents[1]
    from runpy import run_path
    restore = run_path(str(base / 'touchdesigner/storybook/sump/restore.py'))
    restore['prepare_court'](base / 'Court', verify=True)
    entries_to_check = (
        'Lantern.toe',
        'Lantern_Crescent.toe',
        'Lantern_AnimatedDoors.toe',
        'Lantern_PaperTheatre.toe',
        'Lantern_LightPuzzle.toe',
        'Lantern_PaperTheatre_Campaign.toe',
        'Lantern_PaperTheatre_Hybrid.toe',
        'Lantern_Dragon.toe',
        'Lantern_CT5.toe',
        'Lantern_Unified.toe',
        'Lantern_Sump.toe',
        'Lantern_Sump_Traversal.toe',
        'Court/Kingdom.site',
        'Court/Region.npz',
        'Court/World.clumps',
        'Court/World.stands',
        'unreal/Maps/sources.json',
        'unreal/Maps/sky.json',
        'Lantern_LittleFolk.toe',
        'Lantern_SpiritFestival.toe',
    )
    files = [base / name for name in entries_to_check]
    for path in ('Court/Windows/Cairn/Binaries/Win64/Cairn-Win64-Shipping.exe',
                 'CT5/Windows/DowntownCT5/Binaries/Win64/DowntownCT5-Win64-Shipping.exe',
                 'CT5/Windows/Orbit/Crossing.mp4', 'tools/court/data/World.json'):
        if not (base / path).is_file():
            raise FileNotFoundError(path)
    for folder in ('assets', 'CT5/Windows', 'Court/Windows', 'Court/Volumes', 'tools/court/data'):
        for item in sorted((base / folder).rglob('*')):
            rel = item.relative_to(base / folder)
            if 'Saved' in rel.parts or item.match('Manifest_*.txt') or '__pycache__' in rel.parts:
                continue
            files.append(item)
    entries = []
    for path in files:
        # The CT5 gate textures are extracted by TouchDesigner and ignored by Git.
        if path.is_dir() or path.match("assets/storybook/pit_*.png"):
            continue
        digest = hashlib.sha256()
        with path.open('rb') as handle:
            if handle.read(64).startswith(b'version https://git-lfs.github.com/spec/v1'):
                raise ValueError(f'Git LFS pointer cannot be a distributable asset: {path}')
            handle.seek(0)
            for chunk in iter(lambda: handle.read(1024 * 1024), b''):
                digest.update(chunk)
        entries.append({'path': path.relative_to(base).as_posix(), 'bytes': path.stat().st_size,
                        'sha256': digest.hexdigest()})
    manifest = {'touchdesigner_build': '2023.11600', 'files': entries,
                'embedded_resources': 'embedded_resources.json',
                'standard_resources': 'TD installation supplies standard camera/null display geometry'}
    (base / 'docs' / 'resource_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(f'Manifest contains {len(entries)} files')


if __name__ == '__main__':
    main()
