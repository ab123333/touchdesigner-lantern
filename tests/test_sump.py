"""Player-level Sump tests. The replay sends normal controls, never teleports."""
import math
from pathlib import Path
from runpy import run_path

import pytest

from tdmotion.sump import SumpGame


walk = run_path(str(Path(__file__).resolve().parents[1] / 'tools/sump_walk.py'))['walk']
DT = 1 / 30


def hold(game, frames, **buttons):
    for _ in range(frames):
        game.advance(DT, buttons)


@pytest.mark.parametrize('fps,detour,collect', [
    (15, False, True), (30, True, False), (30, True, True), (60, False, False),
])
def test_complete_route(fps, detour, collect):
    game = SumpGame()
    assert (game.x, game.y, game.z) == pytest.approx((0, 0, -10))
    assert not any((game.west, game.east, game.short_w, game.short_e, game.won))
    assert not game.found
    actions = []
    using = False
    cleared_gap = False
    for frame, buttons in enumerate(walk(game, east_detour=detour, collect=collect)):
        assert frame < 120*fps
        if buttons.get('use'):
            assert not using
            actions.append(game.prompt)
        using = bool(buttons.get('use'))
        game.advance(1/fps, buttons)
        if -10.6 < game.x < -9.4 and abs(game.z) < .4:
            assert not game.grounded and game.y > 0
            cleared_gap = True
        if game.y < -10.25:
            assert game.west and game.east
    expected = [3, 4, 7, 5, 7, 4] + ([2, 5, 3] if detour else []) + [7, 12, 13]
    assert [action for action in actions if action != 9] == expected
    assert actions.count(9) == len(game.found) == (3 if collect else 0)
    assert cleared_gap and game.won
    assert game.west and game.east and game.short_w
    assert bool(game.short_e) == detour
    assert game.broken and game.door and game.falls == 0
    assert game.y == pytest.approx(-15) and game.prompt == 14


def test_shortcuts_cannot_be_opened_from_hub():
    game = SumpGame()
    hold(game, 130, dy=-1.)
    assert game.prompt == 6 and 5. < game.z < 5.8
    hold(game, 30, use=True, dy=-1., dash=True)
    assert not game.short_w and game.z < 5.8
    hold(game, 35, dy=1.)
    hold(game, 50, dx=1.)
    assert game.prompt == 6 and 5. < game.x < 5.8
    hold(game, 30, use=True, dx=1., dash=True)
    assert not game.short_e and game.x < 5.8


@pytest.mark.parametrize('valve,lock', [(1, 10), (2, 11)])
def test_skipping_a_valve_leaves_a_physical_barrier(valve, lock):
    game = SumpGame()
    for buttons in walk(game, east_detour=False):
        if game.prompt == lock:
            break
        if buttons.get('use') and game.prompt == 4 and game.focus == valve:
            buttons = {}
        game.advance(DT, buttons)
    assert game.prompt == lock
    hold(game, 35, dx=1. if valve == 1 else -1., use=True)
    assert not game.east and not game.won
    if valve == 1:
        assert not game.west and game.x < 6.
    else:
        assert game.west and game.x > 12.


def test_reset_returns_to_saved_landing_and_lift_can_be_recalled():
    game = SumpGame()
    for buttons in walk(game):
        if game.region == 6 and game.y == -5 and game.x >= -3.:
            break
        game.advance(DT, buttons)
    hold(game, 13, dy=1.)
    assert game.prompt == 1
    hold(game, 1, use=True)
    checkpoint = game.x, game.y, game.z
    hold(game, 13, dy=-1.)
    hold(game, 19, dx=1.)
    assert game.prompt == 7
    # Holding E well beyond arrival must not send the player back down.
    hold(game, 120, use=True)
    assert not game.motion and game.y == pytest.approx(0)
    hold(game, 1, reset=True)
    assert (game.x, game.y, game.z) == pytest.approx(checkpoint)
    assert game.west and game.falls == 0
    hold(game, 13, dy=-1.)
    assert game.prompt == 8
    dock = game.x, game.y, game.z
    hold(game, 75, use=True)
    assert (game.x, game.y, game.z) == pytest.approx(dock)
    hold(game, 18, dx=1.)
    assert game.prompt == 7 and game.grounded


def test_reset_mid_ride_does_not_strand_the_lift():
    game = SumpGame()
    for buttons in walk(game):
        if game.prompt == 7 and buttons.get('use'):
            break
        game.advance(DT, buttons)
    deck = game.focus
    start = game.lifts[deck]
    hold(game, 24, use=True)
    assert game.motion and start < game.lifts[deck] < 0.
    hold(game, 1, reset=True)
    assert not game.motion and game.lifts[deck] == start
    assert (game.x, game.y, game.z) == pytest.approx(game.spawn)


def test_already_collapsed_grate_still_leads_to_lower_level_after_reset():
    game = SumpGame()
    for buttons in walk(game):
        game.advance(DT, buttons)
        if game.broken and not game.motion:
            break
    assert game.y == pytest.approx(-10)
    hold(game, 1, reset=True)
    assert (game.x, game.y, game.z) == pytest.approx((0, 0, -10))
    assert game.west and game.short_w and game.broken
    hold(game, 149, dy=-1.)  # Newly open passage leads to the upper landing.
    assert game.prompt == 8
    hold(game, 70, use=True)
    hold(game, 21, dy=-1.)
    assert game.prompt == 7
    hold(game, 70, use=True)
    assert game.y == pytest.approx(-5)
    hold(game, 109, dx=1.)
    hold(game, 60)
    assert game.falls == 0 and game.grounded and not game.motion
    assert game.y == pytest.approx(-10) and game.x > 16 and game.z > 14


def test_jump_does_not_repeat_while_held():
    game = SumpGame()
    hold(game, 6, accept=True)
    assert not game.grounded and game.y > 0
    hold(game, 27, accept=True)
    assert game.grounded and game.y == pytest.approx(0)
    hold(game, 1)
    hold(game, 3, accept=True)
    assert not game.grounded and game.y > 0


def test_missed_jump_recovers_at_checkpoint():
    game = SumpGame()
    hold(game, 65, dy=-1.)
    assert game.z == pytest.approx(0., abs=.3)
    for _ in range(140):
        game.advance(DT, {'dx': -1.})
        if game.falls:
            break
    hold(game, 80)
    assert game.falls == 1 and game.grounded and not game.won
    assert (game.x, game.y, game.z) == pytest.approx(game.spawn)
    assert not game.west and not game.east


def test_held_camera_toggle_and_camera_relative_sprint():
    game = SumpGame()
    initial_pitch = game.pitch
    hold(game, 20, turn=1., pitch=1., wide=True)
    assert game.first and game.pitch > initial_pitch
    # After turning through nearly 90 degrees, forward should run east.
    hold(game, 8, dy=-1., dash=True)
    assert game.x > 1.5 and abs(game.z+10) < .2
    hold(game, 1, reset=True)
    assert (game.yaw, game.pitch) == pytest.approx((0., initial_pitch))
    hold(game, 1, wide=True)
    assert not game.first


def test_map_toggles_once_per_press_and_stops_movement():
    game = SumpGame()
    position = game.x, game.y, game.z
    hold(game, 12, journal=True, dy=-1.)
    hold(game, 12, dy=-1., accept=True)
    assert (game.x, game.y, game.z) == pytest.approx(position)
    hold(game, 1, journal=True)
    hold(game, 12, dy=-1.)
    assert game.z > position[2]+1.


def test_mouse_displacement_is_applied_once_per_frame_not_per_physics_step():
    # One frame at 120 Hz takes one physics step, a slow frame takes several.
    # Splitting the same physical drag over multiple frames must also agree.
    reference = SumpGame()
    before = reference.yaw, reference.pitch
    reference.advance(1/120, {'look_x': 32, 'look_y': 16})
    assert reference.yaw > before[0] and reference.pitch > before[1]
    target = reference.yaw, reference.pitch
    for fps, frames in ((15, 1), (30, 1), (60, 1), (30, 4), (120, 8)):
        game = SumpGame()
        for _ in range(frames):
            game.advance(1/fps, {'look_x': 32/frames, 'look_y': 16/frames})
        assert (game.yaw, game.pitch) == pytest.approx(target)
        game.advance(DT, {})
        assert (game.yaw, game.pitch) == pytest.approx(target)
        game.advance(DT, {'look_x': -32, 'look_y': -16})
        assert (game.yaw, game.pitch) == pytest.approx(before)


@pytest.mark.parametrize('direction', [-1, 1])
def test_mouse_pitch_stops_at_the_same_limits_as_the_pitch_keys(direction):
    keys, mouse = SumpGame(), SumpGame()
    start = keys.pitch
    hold(keys, 60, pitch=direction)
    assert direction*(keys.pitch-start) > 0
    hold(mouse, 60, look_y=direction*120)
    assert mouse.pitch == pytest.approx(keys.pitch)
    hold(mouse, 1, look_y=-direction*10)
    assert direction*(mouse.pitch-keys.pitch) < 0


@pytest.mark.parametrize('dx,dy', [(0, -1), (-1, 0), (0, 1), (1, 0)],
                         ids=['W', 'A', 'S', 'D'])
def test_mouse_look_preserves_idle_facing_and_steers_wasd(dx, dy):
    game = SumpGame()
    hold(game, 4, dx=1.)  # Let the character finish turning east.
    idle = game.x, game.y, game.z, game.heading
    start_yaw = game.yaw
    hold(game, 3, look_x=48, look_y=-5)
    assert (game.x, game.y, game.z, game.heading) == pytest.approx(idle)
    assert game.yaw > start_yaw
    c, s = math.cos(game.yaw), math.sin(game.yaw)
    hold(game, 6, dx=dx, dy=dy)  # Allow a half-turn while still clear of walls.
    vx, vz = game.x-idle[0], game.z-idle[2]
    distance = math.hypot(vx, vz)
    assert distance > 0
    # Project the displacement onto the camera's right and forward axes.
    assert (vx*c-vz*s, vx*s+vz*c) == pytest.approx((dx*distance, -dy*distance))
    assert (math.sin(game.heading), math.cos(game.heading)) == pytest.approx(
        (vx/distance, vz/distance))


def test_map_discards_mouse_and_keyboard_look_until_closed():
    game = SumpGame()
    hold(game, 1, look_x=20, look_y=10)
    view = game.yaw, game.pitch
    hold(game, 1, journal=True, look_x=18, look_y=4)
    assert game.map_open
    hold(game, 4, look_x=20, look_y=10, turn=1., pitch=1.)
    assert (game.yaw, game.pitch) == pytest.approx(view)
    hold(game, 1, journal=True, look_x=-9, look_y=-7)
    hold(game, 1)
    assert not game.map_open and (game.yaw, game.pitch) == pytest.approx(view)
    hold(game, 1, turn=-1., pitch=-1.)
    assert game.yaw < view[0] and game.pitch < view[1]


def test_victory_locks_mouse_and_keyboard_look():
    game = SumpGame()
    for buttons in walk(game, east_detour=False):
        game.advance(DT, buttons)
    assert game.won
    view = game.yaw, game.pitch
    hold(game, 4, look_x=20, look_y=10)
    assert (game.yaw, game.pitch) == pytest.approx(view)
    hold(game, 4, turn=1., pitch=1.)
    assert (game.yaw, game.pitch) == pytest.approx(view)


def test_complete_route_with_mouse_turns_and_forward_only():
    game = SumpGame()
    for b in walk(game, collect=True):
        if b.get('dx') or b.get('dy'):
            target = math.atan2(b['dx'], -b['dy'])
            delta = math.remainder(target-game.yaw, math.tau)
            b.update(look_x=delta/game.MOUSE_RADIANS, dx=0., dy=-1.)
        game.advance(DT, b)
    assert game.won and game.falls == 0
    assert game.short_w and game.short_e and len(game.found) == 3
