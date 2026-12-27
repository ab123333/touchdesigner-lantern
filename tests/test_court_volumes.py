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
        'time': __import__('time'), 'prepare_court': lambda path, report=None: blocked.wait(5)})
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
    assert renderer.host.startup_timeout == 240
    assert received == ['-NoSound', '-d3d11', '-CourtSite='+str(home/'Kingdom.site'), *args]


def split_first_volume(home):
    import lzma
    folder = home/'Volumes/world'
    info = json.loads((folder/'index.json').read_bytes())
    raw = lzma.decompress((folder/'000.cairn').read_bytes())
    info['pieces'] = []
    for i, data in enumerate((raw[:350_123], raw[350_123:])):
        packed = lzma.compress(data, preset=1)
        (folder/('%03d.cairn' % i)).write_bytes(packed)
        info['pieces'].append(dict(raw=len(data), bytes=len(packed),
                                   sha256=hashlib.sha256(packed).hexdigest()))
    (folder/'index.json').write_text(json.dumps(info))


def test_progress_counts_verified_raw_bytes_and_warm_files(tmp_path):
    home = setup(tmp_path)
    split_first_volume(home)
    trace = []
    total = 2*1_140_003
    prepare(home, report=lambda *a: trace.append(a))
    assert trace == [('world', 0, total), ('world', 350_123, total),
                     ('world', total//2, total), ('textures', total//2, total),
                     ('textures', total, total)]
    warm = []
    prepare(home, report=lambda *a: warm.append(a))
    assert warm == trace[:1] + trace[2:]
    (home/tools['FILES']['textures']).unlink()
    cold = []
    prepare(home, report=lambda *a: cold.append(a))
    assert cold == warm
    assert (home/tools['FILES']['textures']).read_bytes() == (tmp_path/'textures0').read_bytes()


@pytest.mark.parametrize('fault', ['damaged', 'checksum', 'locked'])
def test_loader_never_announces_a_failed_install(tmp_path, monkeypatch, fault):
    import os
    import time
    home = setup(tmp_path)
    split_first_volume(home)
    if fault == 'damaged':
        p = home/'Volumes/world/001.cairn'
        p.write_bytes(bytes(p.stat().st_size))
    elif fault == 'checksum':
        p = home/'Volumes/textures/index.json'
        info = json.loads(p.read_bytes())
        info['sha256'] = 'f'*64
        p.write_text(json.dumps(info))
    else:
        original = os.replace

        def deny_volume(source, dest):
            if dest.suffix == '.ucas':
                raise PermissionError('busy')
            original(source, dest)

        monkeypatch.setattr(os, 'replace', deny_volume)
        monkeypatch.setattr(time, 'sleep', lambda _: None)
    trace = []
    with pytest.raises((ValueError, PermissionError)):
        prepare(home, report=lambda *a: trace.append(a))
    assert trace[-1][1] == (350_123 if fault == 'damaged' else 1_140_003)
    assert all(done < total for _, done, total in trace)
    assert not (home/tools['FILES']['textures']).exists()
    assert not list(home.rglob('*.tmp'))


def test_background_progress_survives_leaving_and_reentering(tmp_path):
    home = setup(tmp_path)
    ready, resume = threading.Event(), threading.Event()
    calls = []

    def unpack(path, report):
        calls.append(path)
        report('world', 12_000_000, 16_000_000)
        ready.set()
        resume.wait(5)
        report('textures', 16_000_000, 16_000_000)

    stage = run_path(str(STORY/'stage.py'), init_globals={
        'UnifiedCampaign': object, 'onExit': lambda: None, 'project': SimpleNamespace(folder=tmp_path),
        'time': __import__('time'), 'prepare_court': unpack})
    renderer = stage['SumpRenderer'].__new__(stage['SumpRenderer'])
    renderer.install = renderer.host = renderer.pose = None
    renderer.render = renderer.rig = SimpleNamespace(store=lambda *a: None, cook=lambda **kw: None)
    renderer.runtime = SimpleNamespace(court_palette=lambda _: {})
    renderer.launch = lambda path: calls.append('launch')
    renderer.start()
    assert ready.wait(3)
    worker = renderer.install[0]
    try:
        renderer.draw(None)
        assert renderer.last_packet[534, 1] == (1, .75, 12., 16.)
        renderer.close()
        renderer.start()
        assert renderer.install[0] is worker
        renderer.draw(None)
        assert renderer.last_packet[534, 1][1] == .75
        assert calls == [home]
    finally:
        resume.set()
        worker.join(timeout=3)
    renderer.draw(None)
    assert renderer.last_packet[534, 1][0] == 3
    assert calls == [home, 'launch']


@pytest.mark.parametrize('error, code', [
    (ValueError('volume'), 1),
    (FileNotFoundError('missing'), 1),
    (OSError(28, 'full'), 2),
    (PermissionError('read only'), 3),
    (FileExistsError('local build'), 4),
])
def test_install_error_cards_keep_the_retry_and_exit_path(tmp_path, error, code):
    stage = run_path(str(STORY/'stage.py'), init_globals={
        'UnifiedCampaign': object, 'onExit': lambda: None, 'time': __import__('time')})
    renderer = stage['SumpRenderer'].__new__(stage['SumpRenderer'])
    renderer.host = renderer.pose = None
    renderer.render = renderer.rig = SimpleNamespace(store=lambda *a: None, cook=lambda **kw: None)
    renderer.runtime = SimpleNamespace(court_palette=lambda _: {})
    renderer.started = 0.
    renderer.install = (SimpleNamespace(is_alive=lambda: False), [error], tmp_path, [(2, .95, 95., 100.)])
    renderer.opening = True
    renderer.draw(None)
    assert renderer.error and not renderer.opening and renderer.install is None
    assert renderer.last_packet[534, 1][0] == -code
    assert not renderer.ready and renderer.host is None


def test_uncached_payloads_show_real_verification_progress(tmp_path):
    home = tmp_path/'Court'
    size = 5_000_013
    for key in tools['FILES']:
        raw = tmp_path/key
        raw.write_bytes(b'C'*size)
        tools['pack'](raw, home/'Volumes', key)
    prepare(home)
    (tmp_path/'.runtime/coast_cache').rename(tmp_path/'no_markers')
    trace = []
    prepare(home, report=lambda *a: trace.append(a))
    assert [done for phase, done, total in trace if phase == 'checking'] == [
        base + offset for base in (0, size) for offset in (0, 2**21, 2**22)]
    assert all(total == 2*size for _, _, total in trace)
    assert all(a[1] <= b[1] for a, b in zip(trace, trace[1:]))
    assert trace[-1] == ('textures', 2*size, 2*size)
    warm = []
    prepare(home, report=lambda *a: warm.append(a))
    assert warm == [item for item in trace if item[0] != 'checking']


def test_same_size_upgrade_does_not_report_a_reversed_scan(tmp_path):
    home = setup(tmp_path)
    prepare(home)
    (home/'Volumes').rename(home/'old')
    setup(tmp_path, 1)
    split_first_volume(home)
    trace = []
    prepare(home, report=lambda *a: trace.append(a))
    assert all(a[1] <= b[1] for a, b in zip(trace, trace[1:]))
    assert trace[-1] == ('textures', 2_280_006, 2_280_006)
    assert (home/'Kingdom.site').read_bytes() == (tmp_path/'world1').read_bytes()


@pytest.mark.parametrize('ready, message, code', [
    (False, 'Timeout waiting for CT5 frame', 5),
    (True, 'Timeout waiting for CT5 frame', 0),
    (False, 'UE exited before first frame (1)', 0),
])
def test_first_frame_timeout_has_its_own_recovery_card(ready, message, code):
    stage = run_path(str(STORY/'stage.py'), init_globals={
        'UnifiedCampaign': object, 'onExit': lambda: None, 'time': __import__('time')})
    renderer = stage['SumpRenderer'].__new__(stage['SumpRenderer'])
    renderer.host = renderer.pose = renderer.install = None
    renderer.render = renderer.rig = SimpleNamespace(store=lambda *a: None, cook=lambda **kw: None)
    renderer.runtime = SimpleNamespace(court_palette=lambda _: {})
    renderer.started = 0.
    renderer.ready = ready
    renderer.failure(RuntimeError(message))
    renderer.draw(None)
    assert renderer.last_packet[534, 1][0] == -code
    assert not renderer.ready and renderer.error == message
