"""Package large, fixed runtime payloads for Git LFS without reducing asset quality."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path

FILES = {
    'world': 'Kingdom.site',
    'textures': 'Windows/Cairn/Content/Paks/Cairn-Windows.ucas',
}


def pack(source, output, key):
    target = output / key
    target.mkdir(parents=True, exist_ok=False)
    digest = hashlib.sha256()
    pieces = []
    size = 0
    with source.open('rb') as stream:
        while True:
            chunk = stream.read(24 * 1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
            # Cooked textures already use Oodle compression. Preserve those bytes.
            packed = lzma.compress(chunk, preset=1) if key == 'world' else chunk
            name = '%03d.cairn' % len(pieces)
            (target / name).write_bytes(packed)
            pieces.append(dict(sha256=hashlib.sha256(packed).hexdigest(),
                               bytes=len(packed), raw=len(chunk)))
            print(key, name, len(chunk), len(packed), flush=True)
    if size < 1000000:
        raise ValueError(f'Missing payload or Git LFS pointer: {source}')
    report = dict(bytes=size, sha256=digest.hexdigest(), pieces=pieces)
    (target / 'index.json').write_bytes((json.dumps(report, indent=2)+'\n').encode('ascii'))
    print(key, len(pieces), size, sum(p['bytes'] for p in pieces), digest.hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('court', type=Path)
    parser.add_argument('output', type=Path, help='Fresh staging directory for Court/Volumes')
    parser.add_argument('--only', choices=FILES)
    args = parser.parse_args()
    for key, name in FILES.items():
        if args.only in (None, key):
            pack(args.court/name, args.output, key)
