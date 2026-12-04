import math

import pytest

from tdmotion.storybook import BookInput, StorybookGame, TURN_SECONDS


def hold(game, seconds, **inputs):
    controls = BookInput(**inputs)
    for _ in range(round(120 * seconds)):
        state = game.advance(1 / 120, controls)
    return state


def walk_to(game, x, **inputs):
    direction = 1 if game.x < x else -1
    for _ in range(1200):
        if direction * (x - game.x) <= 0:
            return
        game.advance(1 / 120, BookInput(move=direction, **inputs))
    pytest.fail(f"Failed to reach {x}. At {game.x}, page {game.page}")


def turn_page(game):
    walk_to(game, 6.75)
    assert game.channels()["turning"] == 1
    old = game.page
    old_pos = (game.x, game.y)
    mid = hold(game, .8, move=1, dash=True)
    assert .4 < mid["turn"] < .55
    assert game.page == old and old_pos == (game.x, game.y)
    assert mid["next_page"] == min(2, old + 1)
    return hold(game, TURN_SECONDS - .8 + .04)


def test_three_spreads_from_spawn_to_ending_and_replay():
    game = StorybookGame()
    # Live performer raises a hand; the controller must strike both wicks in reach.
    pose = dict(tracked=True, raised=1)
    for x in (-3.95, 1.85):
        walk_to(game, x, **pose)
        hold(game, .34, attack=True, **pose)
        hold(game, .08, **pose)
    assert game.mask == 3 and game.hits == 2
    assert turn_page(game)["page"] == 1
    # The performer holds the bridge, the player dashes through the current.
    pose = dict(tracked=True, spread=1)
    walk_to(game, -.90, **pose)
    hold(game, .33, move=1, dash=True, **pose)
    walk_to(game, 2.0)
    assert not game.goal_ready and game.mask == 1 and game.hits == 3
    for x in (2.15, 3.65, 5.15):
        walk_to(game, x)
        hold(game, .04, interact=True)
        hold(game, .12)
    assert game.goal_ready and game.mask == 15 and game.hits == 6
    assert turn_page(game)["page"] == 2
    # Low then high; each bell needs a new, physically intersecting blade.
    walk_to(game, -.85)
    for cue in ("low", "raised"):
        pose = {cue: 1, "tracked": True}
        hold(game, .25, **pose)
        hold(game, .46, throw=True, **pose)
        assert game.mask == (1 if cue == "low" else 3)
        hold(game, 1.70)
    assert game.hits == 8
    assert turn_page(game)["finished"] == 1
    hold(game, .2, move=1, throw=True)
    assert game.finished
    state = hold(game, .08, jump=True)
    assert state["page"] == state["mask"] == state["finished"] == 0
    assert state["x"] < -6.5


def test_lantern_requires_pose_distance_and_swing_direction():
    game = StorybookGame()
    hold(game, .5, raised=1, attack=True, tracked=True)
    assert game.mask == 0
    walk_to(game, -3.85)
    hold(game, .5, attack=True, raised=1)
    assert game.mask == 0  # stale samples without tracking
    hold(game, .25, raised=1, tracked=True)
    hold(game, .02, move=-1, raised=1, tracked=True)
    hold(game, .30, attack=True, raised=1, tracked=True)
    assert game.mask == 0
    hold(game, .02, move=1, raised=1, tracked=True)
    hold(game, .35, attack=True, raised=1, tracked=True)
    assert game.mask == 1
    hold(game, .6, attack=True, raised=1, tracked=True)
    assert game.hits == 1
    walk_to(game, 6.9)
    assert not game.channels()["turning"]


@pytest.mark.parametrize("pose,dashes", [(True, False), (False, True)])
def test_current_requires_both_bridge_and_dash(pose, dashes):
    game = StorybookGame()
    game._open_page(1)
    action = dict(tracked=True, spread=float(pose))
    walk_to(game, -1.35, **action)
    state = hold(game, .65, move=1, dash=dashes, **action)
    assert state["goal_ready"] == 0 and state["x"] < 0


def test_raised_bridge_has_release_grace_and_then_folds():
    game = StorybookGame()
    game._open_page(1)
    assert hold(game, .8, tracked=True, spread=1)["bridge"] == 1
    state = hold(game, 1.0, tracked=False, spread=1)
    assert not state["pose_active"] and state["bridge"] == 1
    assert hold(game, 2.5)["bridge"] == 0


def test_bells_require_a_valid_throw_and_specific_gesture():
    game = StorybookGame()
    game._open_page(2)
    hold(game, .25, tracked=True, low=1)
    hold(game, .5, throw=True, tracked=True, low=1)
    assert game.mask == 0  # from the left margin the blade falls short
    walk_to(game, -.8)
    hold(game, 2.0, tracked=True, raised=1)
    hold(game, .50, throw=True, tracked=True, raised=1)
    assert game.mask == 0
    hold(game, 2.1, tracked=True, low=1)
    hold(game, 1.3, throw=True, tracked=True, low=1)
    assert game.mask == 1 and game.blade_phase == 0
    hold(game, .25, tracked=True, raised=1)
    hold(game, .25, throw=True, tracked=True, raised=1)
    assert game.blade_phase == 0 and game.mask == 1  # still in cooldown


@pytest.mark.parametrize("fps", [24, 30, 60, 120])
def test_fixed_step_motion_and_edge_buffering(fps):
    def sequence(rate):
        g = StorybookGame()
        for _ in range(rate):
            g.advance(1 / rate, BookInput(move=1, jump=True, throw=True))
        return g.channels()
    state, reference = sequence(fps), sequence(120)
    for name in ("x", "y", "phase", "blade_cd", "book_time"):
        assert math.isclose(state[name], reference[name], abs_tol=1e-8)


def test_reset_in_current_chapter_clears_only_page_puzzle():
    game = StorybookGame()
    game._open_page(2)
    walk_to(game, -.8, tracked=True, low=1)
    hold(game, .60, tracked=True, low=1, throw=True)
    assert game.mask == 1
    state = hold(game, .01, reset=True)
    assert state["page"] == 2 and state["mask"] == 0 and state["blade_phase"] == 0
    assert state["x"] < -6


def test_camera_pushes_in_after_landing_and_stays_wide_during_ending():
    game = StorybookGame()
    assert game.channels()['camera_settle'] == 1.
    game.mask = 3
    game.x = 6.8
    hold(game, 1/120)
    hold(game, TURN_SECONDS)
    assert game.page == 1 and game.camera_settle == 0.
    assert hold(game, .39)['camera_settle'] == pytest.approx(.5, abs=.013)
    assert hold(game, .41)['camera_settle'] == 1.
    game._open_page(2)
    game.mask = 3
    game.x = 6.8
    hold(game, 1/120)
    assert hold(game, TURN_SECONDS+.25)['finished']
    assert game.camera_settle == 0.
    assert hold(game, 1/120, jump=True)['camera_settle'] == 0.


def test_lost_pose_clears_charge_and_reacquisition_requires_a_new_gesture():
    game = StorybookGame()
    assert hold(game,.4,tracked=True,raised=1)['pose_active']
    assert hold(game,1/120,tracked=False,raised=1)['pose_charge'] == 0.
    assert not hold(game,1/120,tracked=True,raised=0)['pose_active']
