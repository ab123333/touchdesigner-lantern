"""Exercise the same geometry and joint palette as the lantern_assembly DAT."""
import runpy
import sys
from collections import defaultdict
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest

from tdmotion.attic import Game, Input, TRAY_HIGH, TRAY_LOW

np = pytest.importorskip('numpy')
DT = 1 / 60
STORY = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook'


@pytest.fixture(scope='module')
def room():
    # pack_festival joins these files into a single DAT namespace.
    root = STORY / 'lantern_room'
    module = ModuleType('lantern_assembly')
    for name in ('model', 'warden', 'bearer', 'sanctum', 'props', 'motion', 'sop'):
        path = root / (name + '.py')
        exec(compile(path.read_text(encoding='utf8'), str(path), 'exec'), vars(module))
    return module


@pytest.fixture(scope='module')
def geometry(room):
    return room.assemble_room().arrays()


def test_hybrid_sop_only_builds_live_geometry_and_keeps_the_joint_indices(room, geometry, monkeypatch):
    full = geometry[-1]
    monkeypatch.setattr(room, 'build_warden', Mock(side_effect=AssertionError('3D keeper body')))
    monkeypatch.setattr(room, 'build_sanctum', Mock(side_effect=AssertionError('3D backdrop')))
    pos, ids, paints, faces = room.assemble_room(scenery=False).arrays()
    assert np.isfinite(pos).all() and np.isfinite(paints).all()
    assert {room.GROUPS[i] for i in ids} == set(room.GROUPS) - room.PAPER_GROUPS
    assert set(ids) == set(range(6, 25))
    assert room.GROUPS[6:13] == ('armL', 'foreL', 'fist', 'lantern', 'armR', 'foreR', 'palm')
    assert len(faces) < .35 * len(full)
    a, b, c = pos[faces].transpose(1, 0, 2)
    assert (np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-10).all()
    game = Game()
    game.phase, game.drawer, game.grab, game.planks.mask = 7, 1., .6, 3
    game.tray, game.lamp_x, game.lamp_y = TRAY_HIGH, 365., 424.
    live = room.room_pose(game, scenery=False)
    full = room.room_pose(game)
    np.testing.assert_allclose(live[np.unique(ids)], full[np.unique(ids)])
    for name in room.PAPER_GROUPS - room.PAPER_WARDEN:
        np.testing.assert_array_equal(live[room.GROUPS.index(name)], np.eye(3,4))


def test_hybrid_export_keeps_all_moving_arm_parts_and_original_addresses(room, monkeypatch):
    # Exercise the exporter without writing to either of the player's GLB files.
    with monkeypatch.context() as context:
        context.setattr(sys, 'path', sys.path.copy())
        exporter = runpy.run_path(str(STORY.parents[1] / 'tools/export_lantern_room.py'))
    docs = []
    monkeypatch.setattr(exporter['Glb'], 'write', lambda glb, output: docs.append(glb.doc))
    exporter['export'](None, hybrid=True)
    doc, = docs
    nodes = doc['nodes']
    assert [(n['extras']['paletteIndex'], n['name']) for n in nodes] == [
        (i, room.GROUPS[i]) for i in range(6, 25)]
    tracks = defaultdict(set)
    for channel in doc['animations'][0]['channels']:
        target = channel['target']
        tracks[nodes[target['node']]['name']].add(target['path'])
    for joint in ('armL', 'foreL', 'armR', 'foreR', 'lantern'):
        assert 'rotation' in tracks[joint]
    for joint in ('fist', 'lantern', 'palm', 'tray'):
        assert 'translation' in tracks[joint]


def test_geometry_has_finite_non_degenerate_triangles_for_every_joint(room, geometry):
    points, joints, paints, triangles = geometry
    assert np.isfinite(points).all() and np.isfinite(paints).all()
    assert len(points) == len(joints) == len(paints)
    assert triangles.min() >= 0 and triangles.max() < len(points)
    ids = joints[triangles]
    assert (ids == ids[:, :1]).all()
    assert set(ids[:, 0]) == set(range(len(room.GROUPS)))
    a, b, c = points[triangles].transpose(1, 0, 2)
    assert np.all(np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-10)


def pose(room, game):
    frames = room.room_pose(game)
    assert frames.shape == (len(room.GROUPS), 3, 4)
    assert np.isfinite(frames).all()
    return dict(zip(room.GROUPS, frames))


def test_hand_and_tray_stay_joined_during_lift(room):
    game = Game()
    game.phase, game.planks.mask = 4, 3
    game.x, game.y, game.support = 685., TRAY_LOW, 'tray'
    for _ in range(40):
        game.advance(DT, Input())
        rig = pose(room, game)
        for parent, child, joint in (
            ('armR', 'foreR', (512, 557, -177, 1)),
            ('foreR', 'palm', (594, 555, -60, 1)),
            ('head', 'beard', (450, 256, -190, 1)),
            ('head', 'eyes', (474, 224, -197, 1)),
        ):
            assert (rig[parent] - rig[child]) @ joint == pytest.approx((0, 0, 0), abs=1e-4)
        assert rig['palm'][:, 3] == pytest.approx(rig['tray'][:, 3])
        assert TRAY_LOW + rig['tray'][1, 3] == pytest.approx(game.y)
    assert game.y == TRAY_HIGH


def test_lantern_follows_fist_through_both_shadow_targets(room):
    game = Game()
    game.phase, game.planks.mask, game.tray = 5, 3, TRAY_HIGH
    game.x, game.y, game.support = 862., TRAY_HIGH, 'shelf'
    for phase, frames, target in ((5, 48, (365., 210.)), (6, 110, (365., 424.))):
        for frame in range(frames):
            game.advance(DT, Input(move=float(phase == 6 and frame < 26)))
            rig = pose(room, game)
            for parent, child, joint in (
                ('armL', 'foreL', (185, 342, -155, 1)),
                ('foreL', 'fist', (206, 190, -65, 1)),
                ('fist', 'lantern', (301, 192, -28, 1)),
            ):
                assert (rig[parent] - rig[child]) @ joint == pytest.approx((0, 0, 0), abs=1e-4)
            light = rig['lantern'] @ (302, 300, -28, 1)
            # The lantern sways slightly about its ring while aiming.
            assert light[:2] == pytest.approx((game.lamp_x, game.lamp_y), abs=1.)
        assert (game.lamp_x, game.lamp_y) == target and game.ready
        game.advance(DT, Input(interact=True))
        assert game.phase == phase + 1


def test_two_boards_follow_drag_then_match_walkable_surfaces(room, geometry):
    game = Game()
    game.phase, game.drawer = 2, 1.
    puzzle = game.planks
    points, joints, _, _ = geometry
    rig = pose(room, game)
    assert not rig['plank0'].any() and not rig['plank1'].any()

    def fingers(x, y, ratio):
        gap = 72. * ratio
        return ((x-gap/2)/1280, y/720, (x+gap/2)/1280, y/720, ratio)

    puzzle.start(330.)
    for i in range(2):
        name = 'plank' + str(i)
        x, y = puzzle.home[i]
        tx, ty = puzzle.slots[i]
        center = (tx, 488., 0., 1.)
        if i == 0:
            puzzle.update(DT, {}, set(), fingers(x, y, .75))
        else:
            puzzle.update(DT, {}, {'journal'}, None)
        for frame in range(38):
            if i == 0:
                u = min(frame/30, 1.)
                puzzle.update(DT, {}, set(), fingers(x+(tx-x)*u, y+(ty-y)*u, .2))
            else:
                puzzle.update(DT, dict(use=True, dx=-.45, dy=1.), set(), None)
            assert puzzle.held == i
            px, py, pz = pose(room, game)[name] @ center
            assert (px, py+.15*pz) == pytest.approx(puzzle.pos[i], abs=1e-4)
        assert puzzle.aligned
        puzzle.update(DT, {}, set(), fingers(tx, ty, .8) if i == 0 else None)
        assert puzzle.mask == (1 if i == 0 else 3)
        assert pose(room, game)[name] == pytest.approx(np.eye(3, 4))
        board = points[joints == room.GROUPS.index(name)]
        _, left, right, top = next(s for s in game.surfaces() if s[0] == name)
        assert (board[:, 0].min(), board[:, 0].max()) == pytest.approx((left, right), abs=.5)
        assert board[:, 1].min() == top
    assert puzzle.complete and not puzzle.active


def test_quick_view_shortcut_survives_both_edges_between_frames():
    on_key = runpy.run_path(str(STORY / 'lantern_room/shortcuts.py'))['onKey']
    campaign = runpy.run_path(str(STORY / 'chapters.py'),
                              init_globals=dict(onStart=None, onFrameStart=None))['Campaign']
    app = campaign.__new__(campaign)
    storage = dict(pending=set(), pressed=set())
    app.game = SimpleNamespace(par=Mock(Keyboard=True, Active=True, Invertattacky=False),
                               op=lambda name: defaultdict(lambda: None))
    dat = SimpleNamespace(fetch=storage.__getitem__, store=storage.__setitem__, parent=lambda: app.game)
    app.room = SimpleNamespace(shortcuts=dat)

    def send(key, state):
        on_key(dat, key, key, *([False] * 9), state, 0)

    send('o', True)
    send('o', False)
    assert app.buttons()['orbit']
    assert not app.buttons()['orbit']
    send('2', True)
    assert app.buttons()['2']
    send('2', True)
    assert not app.buttons()['2']
    send('2', False)
    app.game.par.Keyboard = False
    send('o', True)
    send('o', False)
    app.game.par.Keyboard = True
    assert not app.buttons()['orbit']
