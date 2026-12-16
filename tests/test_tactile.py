"""Exercise gameplay -> cue selection without opening TouchDesigner or a HID."""
from pathlib import Path
import runpy
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from tdmotion import attic
from tdmotion.fair import Fair
from tdmotion.island import Island, STOPS
from tdmotion.primer import Primer, BookInput
from tdmotion.tactile import TouchEvents

STORY = Path(__file__).resolve().parents[1] / "touchdesigner/storybook"
PATTERNS = runpy.run_path(str(STORY / "feedback.py"))["PATTERNS"]


def sample(scene, game):
    events = TouchEvents()
    assert events.sample(scene, game) is None

    def read():
        cue = events.sample(scene, game)
        assert cue is None or cue in PATTERNS
        # A second read of one CHOP cook should always be quiet.
        assert events.sample(scene, game) is None
        return cue
    return read


def test_school_full_movement_sequence():
    game = Primer()
    read = sample(0, game)

    def hold(frames, **keys):
        pulses = []
        for _ in range(frames):
            game.advance(1/60, BookInput(**keys))
            if cue := read():
                pulses.append(cue)
        return pulses

    assert hold(45, move=1) == []
    assert hold(26, move=1, jump=True) == ["jump"]
    assert hold(60, move=1) == ["hard_land"]
    assert hold(24, attack=True) == ["slash", "break_seal"]
    hold(55, move=1)
    assert hold(24, move=1, dash=True) == ["dash"]
    hold(60, move=1)
    assert hold(40, throw=True) == ["throw", "bell"]
    assert hold(60, move=1) == [] and game.planks.active
    assert hold(2, reset=True) == [] and game.lesson == 0


def test_short_hop_grab_and_ignored_inputs():
    game = Primer()
    read = sample(0, game)
    game.advance(1/60, BookInput(jump=True))
    assert read() == "jump"
    for _ in range(35):
        game.advance(1/60, BookInput())
        if game.grounded:
            assert read() == "land"
            break
        assert read() is None
    assert game.grounded
    game._pieces = SimpleNamespace(held=0)
    assert read() == "grab"
    game._pieces.held = -1
    assert read() is None
    game.advance(1/60, BookInput(throw=True))
    assert read() == "throw"
    game.advance(1/60, BookInput())
    game.advance(1/60, BookInput(throw=True))
    assert read() is None  # still in cooldown


@pytest.mark.parametrize("is_attic", [False, True])
def test_real_plank_pinch_miss_align_seat_and_tracking_loss(is_attic):
    hero = attic.Game() if is_attic else Primer()
    board = hero.planks
    board.start(3.74)
    read = sample(int(is_attic), hero)

    def hand(pos, closed=False, frames=8):
        x, y = pos
        packet = (x/1280, y/720, x/1280, y/720, .18 if closed else .75)
        cues = []
        for _ in range(frames):
            board.update(1/60, {}, set(), packet)
            if cue := read():
                cues.append(cue)
        return cues

    first = board.home[0]
    assert hand(first, True) == []  # first present the open hand
    assert hand(first) == []
    assert hand(first, True) == ["grab"]
    assert hand(first) == ["reject"]
    assert hand(first, True) == ["grab"]
    assert hand(board.slots[0], True) == ["align"]
    board.update(.16, {}, set(), None)
    assert read() is None and not board.mask
    for i in range(board.count):
        hand(board.home[i], frames=30)
        assert hand(board.home[i], True) == ["grab"]
        assert hand(board.slots[i], True) == ["align"]
        assert hand(board.slots[i]) == ["bridge" if i == board.count-1 else "fit"]
    assert board.complete


def test_drawer_completion_does_not_swallow_simultaneous_jump():
    game = attic.Game()
    game.x = attic.PIN
    read = sample(1, game)
    game.advance(1/60, attic.Input(interact=True))
    assert read() == "pin"
    cues = []
    for _ in range(40):
        game.advance(1/60, attic.Input(jump=game.drawer >= .974))
        if cue := read():
            cues.append(cue)
    assert game.phase == 2 and game.vy < 0
    assert cues == ["drawer", "jump"]


def test_attic_tray_shadow_lock_and_pull_detents():
    game = attic.Game()
    game.phase, game.planks.mask = 2, 3
    game.x, game.y, game.support = 685., game.tray, "tray"
    read = sample(1, game)

    def advance(n=1, **keys):
        pulses = []
        for _ in range(n):
            game.advance(1/30, attic.Input(**keys))
            if cue := read():
                pulses.append(cue)
        return pulses

    assert advance(interact=True) == ["bell"]
    assert advance(48) == ["lift"]
    assert advance(24, move=1) == []
    assert advance(interact=True) == ["wedge"]
    assert advance(5, move=1) + advance(25) == ["align"]
    assert advance(interact=True) == ["lock"]
    assert advance(13, move=1) + advance(40) == ["align"]
    assert advance(interact=True) == ["grab"]
    assert advance(20, down=1) == ["pull", "pull", "lock"]


def test_night_watch_from_embedded_game_channel_changes():
    # The night simulation is embedded in the .toe. Mirror its fields without
    # requiring a local copy of the packed project or a running TD session.
    game = SimpleNamespace(clock=0., phase=0, cart=223., latch=0, detection=0.,
                           hidden=False, boss=0, notice=0.)
    read = sample(2, game)

    def change(**values):
        game.clock += 1/30
        vars(game).update(values)
        return read()

    assert change(cart=254.) is None
    assert change(cart=255.) == "roll"
    assert change(hidden=True) == "hide"
    assert change(hidden=False, detection=.35) == "danger"
    assert change(detection=.71, notice=.17) == "danger"
    assert change(notice=.53, detection=0.) == "caught"
    assert change(phase=1, notice=0.) is None
    assert change(phase=2) == "bell"
    assert change(boss=1) is None
    assert change(boss=2) == "sleeve"
    assert change(boss=3, phase=3) == "rope"
    assert [change(latch=i) for i in (1, 2, 3)] == ["lock", "pull", "lock"]


def test_island_activities_and_back_to_back_travel():
    game = Island()
    read = sample(3, game)

    def step(use=False, dt=1/60, **keys):
        game.update(dict(use=use, **keys), {"use"} if use else set(), dt)
        return read()

    game.update(dict(dx=1), {"dash"}, 1/60)
    assert read() == "dash"
    game.x, game.y = STOPS[3]
    step()
    assert step(use=True) == "miss"
    for _ in range(27):
        step()
    assert step(use=True) == "mill"
    game.x, game.y = STOPS[4]
    step()
    assert step(use=True) == "cast"
    assert [cue for _ in range(100) if (cue := step())] == ["bite"]
    assert step(use=True) == "catch"
    game.x, game.y = STOPS[5]
    for _ in range(90):
        game.update(dict(use=True), set(), 1/60)
        if game.stamps == 7:
            assert read() == "bloom"
            break
        assert read() is None
    assert step(use=True) == "warp"
    assert step(use=True) == "warp"
    assert step() is None
    game.x, game.y = STOPS[6]
    assert step(use=True) == "win"


def test_fair_examples_wrong_answer_and_turn():
    game = Island()
    game.x, game.y = STOPS[9]
    read = sample(3, game)

    def play(edges=(), **keys):
        game.update(keys, set(edges), 1/60)
        return read()

    assert play(["use"]) == "turn"
    assert [cue for _ in range(152) if (cue := play())] == ["note0", "note2", "note1"]
    assert game.fair.state == Fair.PLAY
    assert play(dx=1) is None  # selection tick is audio only
    assert play(["use"]) == "miss"
    assert play(["menu"]) is None
    game.x, game.y = STOPS[10]
    assert play(["use"]) == "turn"
    assert play(["use"]) == "turn"


@pytest.mark.parametrize("connected,cleared,expected", [
    (True, True, [call.stop(), call.play("clear")]),
    (False, True, [call.stop()]),
    (True, False, [call.stop()]),
])
def test_campaign_stops_before_emitting_clear_only_on_success(connected, cleared, expected):
    fake = Mock()
    campaign = runpy.run_path(str(STORY / "chapters.py"), init_globals={
        "_feedback": fake, "onStart": None, "onFrameStart": None,
        "Fair": Fair, "TouchEvents": TouchEvents,
    })["Campaign"]
    app = campaign.__new__(campaign)
    app.current, app.connected, app.island = 1, connected, Island()
    app.game, app.display = Mock(), Mock()
    app.room = Mock()
    app.models, app.animators = [Mock() for _ in range(3)], [Mock() for _ in range(4)]
    app.animate, app.draw_island, app.chime = Mock(), Mock(), Mock()
    campaign.open_chapter.__globals__["uniform"] = Mock()
    app.open_chapter(3, cleared)
    app.room.reset_camera.assert_called_once_with()
    assert fake.method_calls == expected
