"""Replay the school and attic crossings using controller and MediaPipe inputs."""
import json
import math
from pathlib import Path
import runpy
from types import SimpleNamespace

import pytest

from tdmotion.attic import Game as Attic, Input, TRAY_HIGH
from tdmotion.planks import PlankPuzzle
from tdmotion.primer import Primer
from tdmotion.storybook import BookInput, StorybookGame


DT = 1 / 60
ADAPTER = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/adapter.py'


@pytest.fixture
def fingers():
    """Send synthetic landmarks through the same CameraHand reader used by TD."""
    api = runpy.run_path(str(ADAPTER), init_globals=dict(math=math, StorybookGame=StorybookGame))
    camera = api['CameraHand']()
    stamp = 0.

    def sample(point, ratio):
        nonlocal stamp
        stamp += DT
        x, y = point
        gap = 72. * ratio  # palm length is 72 pixels, measured in a 16:9 frame
        landmarks = [dict(x=x/1280, y=y/720) for _ in range(21)]
        landmarks[0]['y'] += 96/720
        landmarks[9]['y'] += 24/720
        landmarks[4]['x'] -= gap/2560
        landmarks[8]['x'] += gap/2560
        packet = dict(resolution=dict(width=1280, height=720),
                      handResults=dict(landmarks=[landmarks]))
        source = SimpleNamespace(fetch=lambda name, default: stamp,
                                 op=lambda name: SimpleNamespace(text=json.dumps(packet)))
        return camera.read(source, stamp)

    return sample


def drag(puzzle, fingers, index, destination=None):
    """Approach open, pinch, move gradually and hold. Release is a separate input."""
    home = puzzle.home[index]
    target = destination or puzzle.slots[index]
    for _ in range(12):
        puzzle.update(DT, {}, set(), fingers(home, .74))
    assert puzzle.hover == index and puzzle.armed
    puzzle.update(DT, {}, set(), fingers(home, .23))
    assert puzzle.held == index and puzzle.event == 'grab'
    events = []
    for frame in range(1, 37):
        u = min(1., frame/30)
        point = tuple(a + (b-a)*u for a, b in zip(home, target))
        # Finger separation fluctuates inside the hysteresis band while held.
        puzzle.update(DT, {}, set(), fingers(point, .4 if frame % 2 else .23))
        assert puzzle.held == index
        events.append(puzzle.event)
    assert events.count('align') == int(puzzle.aligned)


def climb():
    game = Attic()

    def step(frames, **buttons):
        for _ in range(frames):
            game.advance(DT, Input(**buttons))

    step(30, move=1)
    step(1, interact=True)
    step(48)
    assert game.phase == 2 and not game.planks.active
    step(1, jump=True)
    step(55)
    assert game.support == 'drawer0'
    step(20, move=1, jump=True)
    step(38)
    assert game.support == 'drawer1'
    step(35, move=1, jump=True)
    step(24)
    assert game.support == 'drawer2' and game.planks.active
    return game


@pytest.mark.parametrize('first', [0, 1])
def test_attic_two_planks_in_either_order_then_walk_and_lift(fingers, first):
    game = climb()
    puzzle = game.planks
    stand = (game.x, game.y)
    assert not any(name.startswith('plank') for name, *_ in game.surfaces())
    for index in (first, 1-first):
        drag(puzzle, fingers, index)
        assert puzzle.aligned and not puzzle.complete
        assert game.channels()['camera'] == 1.
        # The green highlight owns the release even if the open fingers move.
        x, y = puzzle.slots[index]
        puzzle.update(DT, {}, set(), fingers((x+114., y), .75))
        assert puzzle.pos[index] == puzzle.slots[index]
        assert puzzle.angle[index] == 0. and puzzle.held == -1
        assert puzzle.event == ('fit' if index == first else 'bridge')
        if index == first:
            assert puzzle.active and puzzle.mask == 1 << first
            surfaces = [row for row in game.surfaces() if row[0].startswith('plank')]
            assert surfaces == [('plank'+str(first), x-45.5, x+45.5, 478.)]
            for _ in range(120):
                game.advance(DT, Input(move=1., jump=True, interact=True))
            assert (game.x, game.y) == stand and game.phase == 2

    assert puzzle.complete and not puzzle.active and game.channels()['camera'] == 0.
    supports = set()
    for _ in range(180):
        game.advance(DT, Input(move=1.))
        supports.add(game.support)
        assert game.y <= 478.
        if game.x >= 680.:
            break
    assert {'plank0', 'plank1', 'tray'} <= supports and game.ready
    game.advance(DT, Input(interact=True))
    for _ in range(100):
        game.advance(DT, Input())
    assert game.phase == 4 and game.support == 'tray' and game.y == TRAY_HIGH
    assert [y for surface, _, _, y in game.surfaces() if surface.startswith('plank')] == [478., 478.]


def test_school_air_dash_cannot_skip_gap_and_crossing_stays_solid(fingers):
    game = Primer()
    game.lesson, game.x = 5, 3.38
    assert not any(left <= 5.325 <= right for left, right, *_ in game.platforms)
    for frame in range(140):
        game.advance(DT, BookInput(move=1, jump=frame < 20, dash=frame == 8, interact=True))
        assert game.x < 4.55 and not game.goal_ready
    assert game.grounded and game.planks.active
    drag(game.planks, fingers, 0)
    assert game.planks.aligned
    game.planks.update(DT, {}, set(), fingers(game.planks.slots[0], .8))
    for _ in range(90):
        game.advance(DT, BookInput(move=1))
        assert game.grounded and game.y == 0.
    assert game.goal_ready and game.x > 6.1
    assert sum(left <= 5.325 <= right for left, right, *_ in game.platforms) == 1
    game.advance(DT, BookInput(reset=True))
    assert not game.planks.complete and not game.planks.active
    assert not any(left <= 5.325 <= right for left, right, *_ in game.platforms)


def test_wrong_socket_rejects_and_the_board_springs_back(fingers):
    puzzle = PlankPuzzle(attic=True)
    puzzle.start(330.)
    drag(puzzle, fingers, 0, puzzle.slots[1])
    assert not puzzle.aligned
    puzzle.update(DT, {}, set(), fingers(puzzle.slots[1], .75))
    assert puzzle.event == 'reject' and puzzle.error > 0 and puzzle.mask == 0
    for _ in range(60):
        puzzle.update(DT, {}, set(), None)
    assert puzzle.pos[0] == pytest.approx(puzzle.home[0], abs=.01)
    assert puzzle.active and puzzle.error == 0.


def test_short_dropout_keeps_the_grip_but_requires_a_visible_release(fingers):
    puzzle = PlankPuzzle()
    puzzle.start(3.7)
    drag(puzzle, fingers, 0)
    puzzle.update(DT, {}, set(), (math.nan, .5, .5, .5, .2))
    assert not puzzle.visible and not puzzle.mask
    puzzle.update(DT, {}, set(), fingers(puzzle.slots[0], .24))
    assert puzzle.held == 0 and puzzle.aligned and puzzle.active and not puzzle.mask
    puzzle.update(DT, {}, set(), fingers(puzzle.slots[0], .8))
    assert puzzle.complete and puzzle.event == 'bridge'


@pytest.mark.parametrize('gap, hand', [(1, 'open'), (1, 'far'), (10, 'closed')])
def test_tracking_loss_never_releases_into_the_slot(fingers, gap, hand):
    puzzle = PlankPuzzle()
    puzzle.start(3.7)
    # Entering the image with fingers together must not pick anything up.
    puzzle.update(DT, {}, set(), fingers(puzzle.home[0], .2))
    assert puzzle.held == -1 and not puzzle.armed
    drag(puzzle, fingers, 0)
    assert puzzle.aligned
    for _ in range(gap):
        puzzle.update(DT, {}, set(), None)
        assert not puzzle.visible and not puzzle.mask
    x, y = puzzle.slots[0]
    point = (x-180., y) if hand == 'far' else (x, y)
    puzzle.update(DT, {}, set(), fingers(point, .75 if hand == 'open' else .2))
    assert puzzle.active and puzzle.held == -1 and not puzzle.aligned
    assert not puzzle.complete and puzzle.event is None
    drag(puzzle, fingers, 0)
    puzzle.update(DT, {}, set(), fingers(puzzle.slots[0], .75))
    assert puzzle.complete


def test_take_over_with_stick_after_first_board(fingers):
    game = climb()
    puzzle = game.planks
    puzzle.update(DT, {}, set(), fingers(puzzle.home[0], .7))
    puzzle.update(DT, {}, set(), fingers(puzzle.home[0], .2))
    assert puzzle.held == 0
    puzzle.update(DT, {}, {'journal'}, None)
    assert puzzle.manual and puzzle.held == -1 and not puzzle.mask
    puzzle.update(DT, {}, {'journal'}, None)
    drag(puzzle, fingers, 0)
    puzzle.update(DT, {}, set(), fingers(puzzle.slots[0], .8))
    puzzle.update(DT, {}, {'journal'}, None)
    assert puzzle.manual and puzzle.hover == 1 and puzzle.mask == 1
    assert game.channels()['camera'] == 0.
    puzzle.update(DT, {'use': True}, set(), None)
    for _ in range(37):
        puzzle.update(DT, dict(use=True, dx=-.45, dy=1.), set(), None)
    assert puzzle.held == 1 and puzzle.aligned
    puzzle.update(DT, {}, set(), None)
    assert puzzle.complete


def test_reset_while_dragging_second_board_discards_partial_bridge(fingers):
    game = climb()
    puzzle = game.planks
    drag(puzzle, fingers, 0)
    puzzle.update(DT, {}, set(), fingers(puzzle.slots[0], .8))
    puzzle.update(DT, {}, {'journal'}, None)
    puzzle.update(DT, {'use': True, 'dx': -1}, set(), None)
    assert puzzle.held == 1 and puzzle.mask == 1
    game.advance(DT, Input(reset=True))
    assert not game.planks.active and not game.planks.mask and not game.planks.manual
    assert game.planks.held == -1 and tuple(game.planks.pos) == game.planks.home
    assert game.phase == 0 and game.support == 'floor'
