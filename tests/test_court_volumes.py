"""Tests for fresh checkouts, interrupted installs and release updates."""
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
import hashlib
import json
import threading

import pytest

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT/'touchdesigner/storybook/sump'
prepare = run_path(str(STORY/'restore.py'))['prepare_court']
tools = run_path(str(ROOT/'tools/court/volumes.py'))


def setup(root, version=0):
    home = root/'Court'
    volumes = home/'Volumes'
    for n, key in enumerate(tools['FILES']):
        file = root/(key+str(version))
        file.write_bytes(bytes([n+version])*1_140_003)
        tools['pack'](file, volumes, key)
    return home


def test_first_run_warm_launch_and_upgrade(tmp_path):
    home = setup(tmp_path)
    prepare(home)
    stamps = {}
    for key, name in tools['FILES'].items():
        assert (home/name).read_bytes() == (tmp_path/(key+'0')).read_bytes()
        stamps[key] = (home/name).stat().st_mtime_ns
    prepare(home)
    for key, name in tools['FILES'].items():
        assert stamps[key] == (home/name).stat().st_mtime_ns
    (home/'Volumes').rename(home/'first')
    setup(tmp_path, 1)
    prepare(home)
    for key, name in tools['FILES'].items():
        assert (home/name).read_bytes() == (tmp_path/(key+'1')).read_bytes()
    assert not list(home.rglob('*.tmp'))


@pytest.mark.parametrize('kind', ['missing', 'wrong', 'pointer', 'catalogue', 'decoded'])
def test_incomplete_checkout_leaves_no_partial_map(tmp_path, kind):
    home = setup(tmp_path)
    file = home/'Volumes/world/000.cairn'
    if kind == 'missing':
        file.unlink()
    elif kind == 'wrong':
        file.write_bytes(bytes(file.stat().st_size))
    elif kind == 'pointer':
        file.write_bytes(b'version https://git-lfs.github.com/spec/v1\n')
    else:
        report = file.with_name('index.json')
        info = json.loads(report.read_bytes())
        if kind == 'catalogue':
            info['sha256'] = hashlib.sha256(b'bad').hexdigest()
        else:
            info['pieces'][0]['raw'] -= 43
        report.write_text(json.dumps(info))
    with pytest.raises(ValueError):
        prepare(home)
    assert not (home/'Kingdom.site').exists()
    assert not list(home.rglob('*.tmp'))


def test_existing_unrelated_payload_is_preserved(tmp_path):
    home = setup(tmp_path)
    (home/'Kingdom.site').write_bytes(b'my own build')
    with pytest.raises(FileExistsError):
        prepare(home)
    assert (home/'Kingdom.site').read_bytes() == b'my own build'


def test_early_exit_cannot_start_renderer_on_island(tmp_path):
    (tmp_path/'Court/Volumes').mkdir(parents=True)
    blocked = threading.Event()
    done = []
    stage = run_path(str(STORY/'stage.py'), init_globals={
        'UnifiedCampaign': object, 'onExit': lambda: None, 'project': SimpleNamespace(folder=tmp_path),
        'time': __import__('time'), 'prepare_court': lambda path: blocked.wait(5)})
    renderer = stage['SumpRenderer'].__new__(stage['SumpRenderer'])
    renderer.install = renderer.host = renderer.pose = None
    renderer.render = SimpleNamespace(store=lambda *args: None)
    renderer.launch = lambda path: done.append(path)
    renderer.start()
    worker = renderer.install[0]
    assert renderer.opening
    renderer.close()
    blocked.set()
    worker.join(timeout=3)
    renderer.poll_install()
    assert not renderer.opening and not done
    renderer.start()
    assert done == [tmp_path/'Court'] and renderer.install is None


def test_manifest_matches_published_lf_catalogues():
    """Git checks these JSON files out as LF even on Windows."""
    manifest = json.loads((ROOT/'docs/resource_manifest.json').read_bytes())
    entries = {item['path']: item for item in manifest['files']}
    files = [ROOT/'unreal/Maps/sky.json', ROOT/'unreal/Maps/sources.json',
             *sorted((ROOT/'tools/court/data').glob('*.json')),
             *(ROOT/'Court/Volumes'/key/'index.json' for key in tools['FILES'])]
    for file in files:
        name = file.relative_to(ROOT).as_posix()
        content = file.read_bytes().replace(b'\r\n', b'\n')
        assert entries[name]['bytes'] == len(content), name
        assert entries[name]['sha256'] == hashlib.sha256(content).hexdigest(), name


def test_transient_file_locks_are_retried(tmp_path, monkeypatch):
    import os
    import time
    home = setup(tmp_path)
    original = os.replace
    attempts = {}

    def locked(origin, dest):
        attempts[dest] = attempts.get(dest, 0) + 1
        if attempts[dest] <= 2:
            raise PermissionError('scanner is reading temporary file')
        return original(origin, dest)

    monkeypatch.setattr(time, 'sleep', lambda _: None)
    monkeypatch.setattr(os, 'replace', locked)
    prepare(home)
    assert len(attempts) == 4 and all(x == 3 for x in attempts.values())
    prepare(home, verify=True)
    assert all(x == 3 for x in attempts.values())
    assert not list(home.rglob('*.tmp'))


def test_cache_storage_is_optional(tmp_path, monkeypatch):
    import os
    import time
    home = setup(tmp_path)
    original = os.replace

    def denied(origin, dest):
        if dest.suffix == '.json':
            raise PermissionError('cache is read only')
        return original(origin, dest)

    monkeypatch.setattr(time, 'sleep', lambda _: None)
    monkeypatch.setattr(os, 'replace', denied)
    prepare(home)
    prepare(home, verify=True)
    for key, name in tools['FILES'].items():
        assert (home/name).read_bytes() == (tmp_path/(key+'0')).read_bytes()
    assert not list((tmp_path/'.runtime/coast_cache').iterdir())


def test_payload_write_errors_surface_and_can_be_retried(tmp_path, monkeypatch):
    import os
    import time
    home = setup(tmp_path)
    with monkeypatch.context() as m:
        def reject(*args):
            raise PermissionError('destination is locked')
        m.setattr(time, 'sleep', lambda _: None)
        m.setattr(os, 'replace', reject)
        with pytest.raises(PermissionError, match='destination is locked'):
            prepare(home)
        assert not (home/'Kingdom.site').exists()
        assert not list(home.rglob('*.tmp'))
    prepare(home)
    assert (home/'Kingdom.site').read_bytes() == (tmp_path/'world0').read_bytes()


def test_local_build_arriving_during_retry_is_preserved(tmp_path, monkeypatch):
    import os
    import time
    home = setup(tmp_path)

    def interrupt(origin, dest):
        dest.write_bytes(b'concurrent custom build')
        raise PermissionError('another installer is active')

    monkeypatch.setattr(time, 'sleep', lambda _: None)
    monkeypatch.setattr(os, 'replace', interrupt)
    with pytest.raises(RuntimeError, match='changed during startup'):
        prepare(home)
    assert (home/'Kingdom.site').read_bytes() == b'concurrent custom build'
    assert not list(home.rglob('*.tmp'))


@pytest.mark.parametrize('setting, args', [
    ('30', ['-CairnFPS=30']), (' 40 ', ['-CairnFPS=40']),
    ('', []), ('144', []), ('30 -SomeOption', []),
])
def test_coast_cap_is_optional_and_local(tmp_path, monkeypatch, setting, args):
    import mmap
    monkeypatch.setenv('LANTERN_COAST_FPS', setting)
    monkeypatch.setattr(mmap, 'mmap', lambda *a, **kw: object())
    stage = run_path(str(STORY/'stage.py'), init_globals={
        'UnifiedCampaign': object, 'onExit': lambda: None,
        'project': SimpleNamespace(folder=tmp_path), 'time': __import__('time')})
    renderer = stage['SumpRenderer'].__new__(stage['SumpRenderer'])
    renderer.previous = None
    received = []

    def start(exe, extra):
        received.extend(extra)
        return True

    renderer.host_class = lambda: SimpleNamespace(tag='test', start=start)
    renderer.failure = lambda exc: pytest.fail(str(exc))
    home = tmp_path/'Court'
    with monkeypatch.context() as m:
        m.setattr(Path, 'is_file', lambda _: True)
        m.setattr(Path, 'stat', lambda _: SimpleNamespace(st_size=100_000_000))
        renderer.launch(home)
    assert received == ['-NoSound', '-d3d11', '-CourtSite='+str(home/'Kingdom.site'), *args]
