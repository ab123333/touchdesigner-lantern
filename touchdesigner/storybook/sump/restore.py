"""Rebuild the two large coast payloads on first use after a Git LFS checkout."""


def prepare_court(home, verify=False, report=None):
    """Restore only catalogued volumes. Never overwrite a hand-built payload.

    report(key, done, total) counts uncompressed bytes across both files.
    'checking' measures reading an existing payload with no valid cache.
    The final chunk only counts once the entire file is verified and installed.
    """
    import hashlib
    import json
    import os
    from pathlib import Path
    import tempfile
    import time

    home = Path(home).resolve()
    volumes = home / 'Volumes'
    if not volumes.exists():
        return  # Direct offline UE build or older checkout with loose assets.
    targets = (
        ('world', home / 'Kingdom.site'),
        ('textures', home / 'Windows/Cairn/Content/Paks/Cairn-Windows.ucas'),
    )
    state = home.parent / '.runtime' / 'coast_cache'

    def sha(path, on_read=None):
        digest = hashlib.sha256()
        with path.open('rb') as file:
            for block in iter(lambda: file.read(2*1024*1024), b''):
                digest.update(block)
                if on_read:
                    on_read(file.tell())
        return digest.hexdigest()

    def stamp(path):
        if not path.is_file():
            return None
        stat = path.stat()
        return [stat.st_size, stat.st_mtime_ns]

    def replace(source, dest, before=None):
        # Scanners can briefly keep a newly closed file open on Windows.
        # This runs on the loader thread. Recheck ownership after each wait.
        for delay in (0, .04, .08, .16, .32, .48, .72, 1.0):
            if delay:
                time.sleep(delay)
            if before is not None and not before():
                return
            try:
                os.replace(source, dest)
                return
            except PermissionError as exc:
                if delay == 1.0 or getattr(exc, 'winerror', None) not in (None, 5, 32, 33):
                    raise

    def discard(path):
        # Best-effort cleanup must never hide a validation error.
        if path is not None:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass

    def remember(marker, target, digest):
        temp = None
        try:
            state.mkdir(exist_ok=True, parents=True)
            with tempfile.NamedTemporaryFile(dir=state, delete=False, mode='w', encoding='ascii') as stream:
                temp = Path(stream.name)
                json.dump([digest, stamp(target)], stream)
            replace(temp, marker)
            temp = None
        except OSError:
            # The payload is valid. A cache miss only costs a hash on next use.
            pass
        finally:
            discard(temp)

    catalogues = []
    for key, target in targets:
        pieces = volumes / key
        index = json.loads((pieces / 'index.json').read_text(encoding='utf-8-sig'))
        expected = index['sha256']
        if (target.resolve() != target or not 0 < len(index['pieces']) < 512 or
                not 0 < index['bytes'] < 4*1024**3 or len(expected) != 64 or
                sum(e['raw'] for e in index['pieces']) != index['bytes']):
            raise ValueError('Invalid coast catalogue for '+key)
        catalogues.append((key, target, pieces, index))

    total = sum(index['bytes'] for _, _, _, index in catalogues)
    complete = 0
    for key, target, pieces, index in catalogues:
        expected = index['sha256']
        start = complete
        complete += index['bytes']
        if report:
            report(key, start, total)
        marker = state / (key+'.json')
        try:
            memo = json.loads(marker.read_text(encoding='ascii'))
        except (OSError, ValueError):
            memo = None
        existing = stamp(target)
        marked = isinstance(memo, list) and len(memo) == 2 and memo[1] == existing
        observed = None
        if existing and existing[0] == index['bytes']:
            accepted = not verify and memo == [expected, existing]
            if not accepted:
                # A previously installed version of exactly this size may
                # need replacing. Only count a scan toward progress when it
                # cannot cause a second pass from zero for the same payload.
                def checking(done):
                    if done < index['bytes']:
                        report('checking', start + done, total)

                trace = report and (not marked or memo[0] == expected)
                if trace:
                    checking(0)
                observed = sha(target, checking if trace else None)
                accepted = observed == expected
            if accepted:
                if memo != [expected, existing]:
                    remember(marker, target, expected)
                if report:
                    report(key, complete, total)
                continue
        if existing:
            # Only replace a prior, unmodified, auto-restored version or a
            # Git LFS pointer. A developer may have compiled their own file.
            with target.open('rb') as stream:
                pointer = stream.read(64).startswith(b'version https://git-lfs.github.com/spec/v1')
            if not pointer and not (marked and (observed or sha(target)) == memo[0]):
                raise FileExistsError('Keep the local build safe. Move it before restoring '+str(target))

        digest = hashlib.sha256()
        target.parent.mkdir(parents=True, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=target.parent, prefix='.coast-', suffix='.tmp', delete=False) as stream:
                temp = Path(stream.name)
                for i, entry in enumerate(index['pieces']):
                    piece = pieces / ('%03d.cairn' % i)
                    if not (0 < entry['raw'] <= 24*1024**2 and
                            0 < entry['bytes'] <= 26*1024**2 and
                            piece.is_file() and piece.stat().st_size == entry['bytes']):
                        raise ValueError('Missing or incomplete coast volume. Check Git LFS for '+str(piece))
                    data = piece.read_bytes()
                    if hashlib.sha256(data).hexdigest() != entry['sha256']:
                        raise ValueError('Damaged coast volume '+str(piece))
                    if key == 'world':
                        import lzma
                        reader = lzma.LZMADecompressor(memlimit=64*1024**2)
                        data = reader.decompress(data, max_length=entry['raw']+1)
                        if not reader.eof or reader.unused_data:
                            raise ValueError('Unexpected data in '+str(piece))
                    if len(data) != entry['raw']:
                        raise ValueError('Incorrect size for '+str(piece))
                    digest.update(data)
                    stream.write(data)
                    del data
                    if report and stream.tell() < index['bytes']:
                        report(key, start + stream.tell(), total)
                if stream.tell() != index['bytes'] or digest.hexdigest() != expected:
                    raise ValueError('Coast content check failed for '+key)
            def unchanged():
                if stamp(target) == existing:
                    return True
                if not target.is_file() or sha(target) != expected:
                    raise RuntimeError('File changed during startup '+str(target))
                return False  # Another instance installed the very same bytes.

            replace(temp, target, unchanged)
            if report:
                report(key, complete, total)
            remember(marker, target, expected)
        finally:
            discard(temp)
