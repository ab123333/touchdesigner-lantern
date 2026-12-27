"""Play the same controller that is embedded in both release projects."""
import json
import math
from pathlib import Path
from runpy import run_path

import numpy as np
import pytest


ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / 'Court' / 'Region.npz'
M = run_path(str(ROOT / 'tools/court/source.py'))['load']()


@pytest.fixture
def game(tmp_path):
    return M.Pilgrimage(WORLD, tmp_path / 'save' / 'journey.json')


def resume(game):
    game.write_progress()
    assert game.record_error == ''
    assert not list(game.record.parent.glob('*.tmp'))
    return M.Pilgrimage(WORLD, game.record)


def cellar(game, shortcut=False):
    game.brand = 3
    game.scars = {4}
    game.x, game.y, game.z = (0., 80., 193.1)
    game._descend(shortcut)


def test_restore_previous_coast_save_with_no_lower_chamber(game):
    game.bond, game.ashes, game.recovered = 2, 6, 14
    game.kindled, game.hearth = 5, 2
    game.wind_song, game.winch, game.lens = True, True, 1
    game.scars = {2, 7}
    game.pilgrim_steps = 432.765
    game.lost_ash = (0., 88., -710., 2)
    game.write_progress()
    old = json.loads(game.record.read_text())
    for key in ('below', 'salt_open', 'debt_under'):
        old.pop(key)
    game.record.write_text(json.dumps(old))
    g = M.Pilgrimage(WORLD, game.record)
    assert g.outside and g.hearth == 2 and g.spawn == M.trail_camp(2)
    assert g.lost_ash == game.lost_ash and g.ashes == 6 and g._hidden_debt is None
    assert not g.salt_open and g.wind_song and g.draw_age == 1. and g.sight_turn == [1., 0.]
    assert not g.star.alive and not g.foes[2].alive
    assert g.pilgrim_steps == pytest.approx(432.765)
    assert (g.max_hp, g.max_stamina, g.bond) == (142, 130., 2)
    stats = (g.max_hp, g.max_stamina, g.charges)
    g._recover()
    assert (g.max_hp, g.max_stamina, g.charges) == stats


def test_ashes_survive_crossing_the_threshold_without_cloning(game):
    debt = (.58, 79.6, 193., 6)
    game.lost_ash = debt
    cellar(game)
    assert game._hidden_debt == debt and not game.lost_ash
    g = resume(game)
    assert not g.outside and g._hidden_debt == debt and not g.lost_ash
    g._ascend()
    assert g.lost_ash == debt and not g._hidden_debt
    g._descend(True)
    g.ashes = 4
    g._lost()
    assert g.lost_ash[-1] == 4 and not g._hidden_debt
    g._ascend()
    new = resume(g)
    assert new.outside and not new.lost_ash and new._hidden_debt[-1] == 4
    new._descend(False)
    assert new.lost_ash[-1] == 4 and not new._hidden_debt


@pytest.mark.parametrize('lamp', (1, 2, 3))
def test_rekindle_inside_at_actual_lamp_and_keep_machines(game, lamp):
    cellar(game, True)
    game.link = lamp == 3
    game.salt_open = True
    game.found = {13, 14, 15}
    game.reinforced = True
    game.foes[0].hp = 0
    game.foes[0]._act('dead', .5)
    game._light(lamp)
    game.lost_ash = (1., -32.75, -25., 5)
    g = resume(game)
    assert not g.outside and g.camp == lamp
    assert g.spawn == M.FOUNDRY_RESTS[lamp-1]
    assert (g.x, g.y, g.z) == pytest.approx(g.spawn)
    assert g.door and g.west and g.east and g.short_e and g.short_w
    assert g.anim[1:10] == [1.]*9
    assert g.link == (lamp == 3) and g.seal_age == float(g.link)
    assert g.salt_open and g.salt_age == 1.
    assert g.found == game.found and g.reinforced and not g.foes[0].alive
    assert g.lost_ash == game.lost_ash and g._hidden_debt is None
    g._ascend()
    assert g.outside and len(g.foes) == 22 and not g.foes[4].alive
    assert not g.lost_ash and g._hidden_debt == game.lost_ash


@pytest.mark.parametrize('stop,expected', [
    (16, (-.78, 0., -7.4)), (17, (-1.88, -5., 13.3)), (18, (19.49, -10., 13.8)),
])
def test_drain_rest_is_not_overwritten_by_the_crypt_lamps(game, stop, expected):
    cellar(game)
    game._drain_rest = stop
    loaded = resume(game)
    assert not loaded.outside and loaded._drain_rest == stop and not loaded._under_lamp
    assert loaded.spawn == expected


@pytest.mark.parametrize('key,bad', [
    ('below.lamp', 4), ('below.lamp', True), ('below.removed', [100]),
    ('below.found', [14, 16]), ('below.drain', 16), ('below.link', False),
    ('below.reinforced', True), ('below.west', 1), ('below.door', False),
    ('debt', [.0, -.1, -9., True]), ('debt', [.0, float('nan'), -3., 4]),
    ('debt', [.0, -81., -9., 2]), ('debt', [True, 0, 0, 2]), ('debt', []),
    ('hearth', 4), ('brand', 2), ('fallen', []), ('fallen', [4, 3]),
    ('kindled', 0), ('steps', 'NaN'), ('format', True), ('won', True)
])
def test_invalid_progress_never_spawns_inside_scenery_or_applies_half_a_save(game, key, bad):
    cellar(game, True)
    game.link = True
    game.ashes = 13
    game._light(3)
    game.write_progress()
    data = json.loads(game.record.read_text())
    if '.' in key:
        cat, field = key.split('.')
        data[cat][field] = bad
    else:
        data[key] = bad
    raw = json.dumps(data)
    game.record.write_text(raw)
    g = M.Pilgrimage(WORLD, game.record)
    assert g.outside and g.spawn == M.OVERLOOK and not g.ashes and not g.brand
    assert g.star.alive and g.foes[4].alive and not g.lost_ash
    assert game.record.read_text() == raw


def test_failed_save_reports_error_and_retry_leaves_a_readable_file(game):
    game.record.parent.write_text('occupied')
    game.ashes = 17
    game.write_progress()
    assert game.record_error and game.record.parent.read_text() == 'occupied'
    game.record.parent.unlink()
    assert resume(game).ashes == 17


def place(g, point):
    g.x, g.y, g.z = point
    g.grounded = True
    g.vy = g.speed = g.wake = 0.
    g._broadphase()
    g.refresh()


def test_tide_lens_snap_is_one_action_and_remains_open(game):
    place(game, M.SALT_LENS)
    assert game.focus == 364 and game.on_walkway
    game.advance(1/30., {'snap': True})
    assert game.salt_open and game.lit and game.ashes == 2
    for _ in range(60):
        game.advance(1/30., {'snap': True})
    assert game.salt_age == 1. and game.ashes == 2
    assert resume(game).salt_open


def test_365_metre_marker_is_on_the_measured_return_path():
    assert math.dist(M.pilgrim_post(365.), M.LAST_POST) < 1.e-5
    assert 1.8 < math.dist(M.PILGRIM_CHARM, M.LAST_POST) < 2.5
    assert M.ROAD_TOTAL > 365.


def test_distinct_rigs_and_health_slots_even_in_a_large_world(game):
    assert len(game.foes) == len(M._COAST_SUIT) == 22
    for j in (7, 4, 8, 11, 21):
        foe = game.foes[j]
        place(game, (foe.x, foe.y, foe.z-3.))
        game._lock(j)
        d = M.court_palette(game)
        assert d.shape == (640, 3, 4) and np.isfinite(d).all()
        rows = d[524:531, 0, :3]
        assert np.any(np.linalg.norm(rows-[foe.x, foe.y, foe.z], axis=1) < .02)
        if j in (4, 7):
            assert d[560 if j == 7 else 176].any()
            assert not d[176 if j == 7 else 560].any()
    cast = M.court_cast(game, (7, 8, 9, 10, 11, 12, 13))
    assert cast[7] == 10 and sorted(cast.values()) == [2, 3, 4, 5, 6, 7, 10]
    cellar(game)
    assert M.court_cast(game, range(5))[4] == 9


def test_seals_turn_independently_and_bridge_hardware_follows_the_crank(game):
    game.brand = 2
    a = M.court_palette(game)
    game.clock += 1.
    game.draw_age = .473
    b = M.court_palette(game)
    assert np.array_equal(a[635], b[635]) and not np.array_equal(a[636], b[636])
    for row in (41, 42, 52, 618):
        assert np.allclose(a[row, :, 3], b[row, :, 3])
        assert not np.allclose(a[row, :, :3], b[row, :, :3])
    assert not a[45].any() and a[46].any()


def test_four_swinging_bells_match_the_melee_hazards(game):
    for clock in (.0, .32, .71, 2.6):
        game.bell_time = clock
        d = M.court_palette(game)
        for j, slot in enumerate((619, 637, 638, 639)):
            b = d[36+j]
            centre = b[:, 3] + b[:, :3] @ np.array((.0, -4.18, .0))
            assert np.allclose(centre, M.bell_position(j, clock), atol=1.e-4)
            pin = b[:, 3] + b[:, 1]*(-4.68+1.5*.59)
            assert np.allclose(d[slot, :, 3], pin, atol=1.e-4)


def test_chest_hinge_follows_collection_and_stays_open_after_restore(game):
    cellar(game, True)
    a = M.court_palette(game)
    assert a[621].any()
    place(game, (-22.6, .0, -3.6))
    assert (game.prompt, game.focus) == (9, 13)
    game.use()
    assert 13 in game.found
    b = M.court_palette(game)
    assert not b[621].any() and np.allclose(a[13], b[13])
    game.clock += .72
    c = M.court_palette(game)
    assert np.allclose(c[13, :, 3], a[13, :, 3])
    assert not np.allclose(c[13], a[13])
    assert np.allclose(c[13], M.court_palette(resume(game))[13])


def test_final_clapper_has_its_own_pivot_and_swing(game):
    cellar(game, True)
    game.ringing = .54
    d = M.court_palette(game)
    p = np.array((.0, -31.68+1.5*.94, -36.77))
    pin = d[125, :, :3] @ p + d[125, :, 3]
    assert np.allclose(pin, d[634, :, 3])
    assert not np.allclose(d[125, :, :3], d[634, :, :3])


def test_portrait_pauses_combat_and_does_not_retarget_on_return(game):
    foe = game.foes[4]
    place(game, (foe.x, M.court_floor(foe.x, foe.z-4.8), foe.z-4.8))
    game.last_floor = game.y
    game._lock(4)
    game.advance(1/30, {'heavy': True})
    assert game.locked == 4 and game.action == 'heavy'
    def state():
        return (game.x, game.y, game.z, game.yaw, game.pitch, game.heading,
                game.boom, game.hp, game.stamina, game.ashes, game.lit,
                game.clock, game.bell_time, game.action, game.action_t,
                game.locked, game.charges, game.first, game.ride_mix,
                foe.hp, foe.x, foe.y, foe.z, foe.action_t, foe.heading)
    snapshot = state()
    game.advance(1/30, {'orbit': True})
    p = game.portrait
    assert p.kind == p.HERO and p.subjects[p.OTHER][1] == 1
    first = M.court_palette(game)
    for j in range(62):
        game.advance(1/30, dict(dy=-1., look_x=6, turn=.5, pitch=.2, attack=True,
                                snap=True, heal=True, use=True, accept=True))
    close = M.court_palette(game)
    assert np.array_equal(first[152:200], close[152:200])  # Both suits stay still.
    assert close[143, 0, 1] < first[143, 0, 1]
    assert close[537, 2, 1] == 0 and p.lift > 0 and p.zoom == 1.
    assert p.yaw != first[28, 1, 0] and p.pitch > 0
    game.advance(1/30, {'journal': True})
    assert p.kind == p.OTHER and p.lift == p.zoom == 0.
    for _ in range(5):
        game.advance(1/30, {'journal': True, 'run_key': True})
    assert p.lift < 0 and p.kind == p.OTHER and not game.map_open
    assert state() == snapshot and not game.events and not game.combat_events
    game.advance(1/30, dict(orbit=True, run_key=True, use=True, attack=True))
    assert game.portrait is None and state() == snapshot
    game.advance(1/30, {})
    assert game.clock > snapshot[11] and game.action == 'heavy'
    assert game.locked == 4 and not game.map_open and not game.sprint_hold


@pytest.mark.parametrize('idx,slot', [(4, 1), (7, 10), (-4, 9), (11, 3)])
def test_portrait_uses_the_actual_nearby_suit_and_keeps_its_pose(game, idx, slot):
    if idx < 0:
        cellar(game, True)
    f = game.foes[abs(idx)]
    place(game, (f.x, f.y, f.z+(4.76 if idx < 0 else -4.76)))
    game.last_floor = game.y
    game._lock(abs(idx))
    game.advance(1/30, {'orbit': True})
    game.advance(1/30, {'journal': True})
    p = game.portrait
    assert p.kind == p.OTHER and p.subjects[p.OTHER][1] == slot
    assert (p.subject.x, p.subject.z) == (f.x, f.z)
    for _ in range(40):
        game.advance(1/30, {'dy': -1.})
    d = M.court_palette(game)
    assert np.isfinite(d).all() and d[28, 0, 3] > .48
    assert np.isclose(np.linalg.norm(d[28, 0, :3]-p.mask), d[28, 0, 3], atol=1.e-4)
    assert d[537, 2, 0] == p.OTHER and game.locked == abs(idx)


def test_glass_can_select_the_monk_without_ignoring_an_actual_wall(game):
    place(game, (2.1, M.court_floor(2.1, 7.26), 7.26))
    walls = game._walls.copy()
    game.advance(1/30, {'orbit': True})
    p = game.portrait
    assert p.subjects[p.OTHER][1] == 8 and game._walls == walls
    game.advance(1/30, {})
    game.advance(1/30, {'orbit': True})
    x, z = (game.x+game.guide.x)*.5, (game.z+game.guide.z)*.5
    game._walls.append((x-1., x+1., z-1., z+1., game.y-1., game.y+3.))
    assert p.OTHER not in M.CoastPortrait(game).subjects


def test_first_person_glass_hides_the_rig_and_respects_camera_and_map(game):
    game.advance(1/30, {'wide': True})
    assert game.first
    game.advance(1/30, {'orbit': True})
    p = game.portrait
    assert p.kind == p.SCENE
    for _ in range(44):
        game.advance(1/30, {'dy': -1., 'look_y': 2.})
    d = M.court_palette(game)
    assert d[143, 0, 1] == 22 and not d[152:176].any()
    assert d[28, 0, 3] == 0 and d[28, 0, 1] == pytest.approx(game.y+1.847)
    game.advance(1/30, {'journal': True})
    assert p.kind == p.HERO and M.court_palette(game)[154].any() and game.first
    game.advance(1/30, {'orbit': True, 'accept': True, 'dodge': True})
    game.advance(1/30, {'accept': True, 'dodge': True})
    assert game.first and game.grounded and game.action == 'idle'
    game.advance(1/30, {'journal': True})
    game.advance(1/30, {'orbit': True})
    assert game.portrait is None and game.map_open


def test_mounted_glass_has_separate_rider_and_horse(game):
    game.advance(1/30, {'ride': True})
    for _ in range(40):
        game.advance(1/30, {})
    game.advance(1/30, {'orbit': True})
    d = M.court_palette(game)
    assert game.mount and d[392:425].any() and d[152:176].any()
    game.advance(1/30, {'journal': True})
    d = M.court_palette(game)
    assert not d[392:425].any() and not d[152:176].any()
    game.advance(1/30, {'orbit': True})
    assert game.mount and M.court_palette(game)[392:425].any()


def test_portrait_cannot_clip_into_a_wall_behind_the_observer(game):
    # This guard's wagon sits inside the comfort margin on the left of the
    # lens. Pointing away from the cart should never retract into the helmet.
    f = game.foes[11]
    place(game, (f.x, M.court_floor(f.x, f.z-4.76), f.z-4.76))
    game.last_floor = game.y
    game._lock(11)
    game.advance(1/30, {'orbit': True})
    p = game.portrait
    assert M.court_palette(game)[28, 0, 3] > 2.
    game.advance(1/30, {'journal': True})
    assert p.kind == p.OTHER and p.slot == 3
    for j in range(99):
        game.advance(1/30, dict(dy=-1. if j < 35 else .0, dx=1. if j<53 else -1.))
        d = M.court_palette(game)
        x, y, z, arm = d[28, 0]
        assert arm >= .72*p.scale - 1.e-5
        assert not any(a <= x <= b and c <= z <= e and lo <= y <= hi
                       for a, b, c, e, lo, hi in game._walls)
        assert not d[152:176].any() and not d[615].any() and d[224:248].any()
    game.advance(1/30, {'reset': True})
    assert p.zoom == 0. and p.kind == p.OTHER
    game.advance(1/30, {'journal': True})
    game.advance(1/30, {})
    game.advance(1/30, {'journal': True})
    assert p.kind == p.HERO and M.court_palette(game)[152:176].any()


def test_portrait_never_interrupts_or_captures_a_lift_or_conversation(game):
    game.move_to((game.x, game.y+3., game.z), 'lift', .84, 12)
    game.advance(1/30, {'orbit': True})
    assert game.motion and game.portrait is None
    game.motion = None
    game.talk = 2.
    game.advance(1/30, {})
    game.advance(1/30, {'orbit': True})
    assert game.talk > 0 and game.portrait is None
    game.talk = 0.
    game.advance(1/30, {'orbit': True})
    assert game.portrait is None  # O held while a conversation ended.
    game.advance(1/30, {})
    game.advance(1/30, {'orbit': True})
    assert game.portrait is not None


@pytest.mark.parametrize('start,azimuth', [(-.49,.0284), (-1.91,.79)])
def test_tower_lift_centres_the_rider_before_clearing_the_hatch(game, start, azimuth):
    x, y, z = M.LIGHTHOUSE
    for up, offset in ((True, start), (False, -1.38*start)):
        place(game, (x, y + (0. if up else M.LIFT_TOP), z+offset))
        game.yaw = game.heading = azimuth + (0. if up else math.pi)
        game.pitch = .2324 if up else .046
        game.last_floor = game.y
        if not up:
            game.brand |= 2  # On the return trip the nearby beacon is lit.
        game.advance(1/30, {})
        assert game.focus == (322 if up else 323)
        game.advance(1/30, {'use': True})
        assert game.motion and game.motion[0] == 'kiln'
        for frame in range(166):
            if .24 < game.deck < 38.76:
                assert abs(game.x-x) + abs(game.z-z) < .001
            if 4. < game.deck < 38.4 and not frame % 2:
                pose = M.court_palette(game)
                u, v, w, reach = pose[28, 0]
                radius = math.hypot(u-x, w-z)
                assert 1.1 < reach and radius < 3.01
                if 38.18 < v-y < 39.17:
                    assert radius < 2.  # Inside the 2.18 m opening.
                if game.deck > 36.:
                    assert pose[461, 0, 3] > x+2.1 and pose[460, 0, 3] < x-2.1
                assert np.isclose(pose[429, 1, 3], game.y)
            game.advance(1/30, {})
        assert not game.motion and game.grounded and game.alive
        assert game.y == pytest.approx(y+(M.LIFT_TOP if up else 0.))


@pytest.mark.parametrize('angle,tilt', [(2.75,.05), (2.75,.364), (3.78,.05), (3.17,.364)])
def test_lens_clears_finials_and_beacon_on_turning_back(game, angle, tilt):
    # Walk from the landing rather than putting the rider in the hearth.
    x, y, z = M.LIGHTHOUSE
    game.deck = M.LIFT_TOP
    place(game, (x, y+game.deck, z))
    game.last_floor = game.y
    game.heading = game.yaw = 0.
    for _ in range(28):
        if game.focus == 324:
            break
        game.advance(1/30, {'dy': -1.})
    assert game.focus == 324
    game.advance(1/30, {'snap': True})
    assert game.brand & 2
    walls = list(game._walls)
    game.yaw, game.pitch, game.boom = angle, tilt, 4.85
    u, v, w, radius = M.court_palette(game)[28, 0]
    assert .82 < radius < 3.55
    assert math.hypot(u-M.WATCH_FIRE[0], w-M.WATCH_FIRE[2]) > .92
    detail = game.view_index.at(x, z)
    assert detail and game._walls == walls
    assert not any(a-.1 <= u <= b+.1 and c-.1 <= w <= d+.1 and lo <= v <= hi
                   for a,b,c,d,lo,hi in detail)
    game.advance(1/30, {'orbit': True})
    assert game.portrait is not None
    for _ in range(39):
        game.advance(1/30, {'dx': 1.})
        u, v, w, radius = M.court_palette(game)[28, 0]
        assert radius > .7
        assert not any(a <= u <= b and c <= w <= d and lo <= v <= hi
                       for a,b,c,d,lo,hi in detail)
    assert game._walls == walls
