"""Restore the game's embedded artwork only when a portable copy needs it."""
import base64
import hashlib
import os
import tempfile
from pathlib import Path


def restore_assets(game):
    base = Path(project.folder).resolve()
    index = game.op('art_index').text.splitlines()
    missing = []
    for entry in index:
        name, digest = entry.split()
        path = (base / name).resolve()
        if not path.is_relative_to((base / 'assets').resolve()):
            raise ValueError('Invalid campaign asset path: ' + name)
        if not path.exists() or (path.stat().st_size < 256 and path.read_bytes().startswith(b'version https://git-lfs.github.com/')):
            missing.append((path, digest))
    if not missing:
        return
    for path, digest in missing:
        raw = base64.b64decode(game.op('art_' + digest[:12]).text)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError('Campaign artwork checksum mismatch: ' + path.name)
        path.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            f.write(raw)
        os.replace(f.name, path)
    for node in game.children:
        if node.type == 'moviefilein' and node.par.file.eval().startswith('assets/'):
            reload_file = getattr(node.par, 'reloadpulse', None)
            if reload_file is not None:
                reload_file.pulse()
            node.cook(force=True)
