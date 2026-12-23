"""Exercise the embedded score and campaign mix without a TouchDesigner process."""
import math
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace as NS

import pytest


SITE = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/sump'
IslandMusic = run_path(str(SITE/'music.py'))['IslandMusic']


def test_one_percentage_point_per_actual_wrap_with_cap():
    score = IslandMusic()
    assert score.advance(0, 1000, None, 0) == .40
    for loop in range(1, 64):
        score.advance(997, 1000, None, .01)
        expected = min(40 + loop, 100) / 100
        for sample in (2, 2, 12):
            assert score.advance(sample, 1000, None, .01) == expected


def test_missing_info_and_mid_track_rewind_do_not_add_loops():
    score = IslandMusic()
    for sample, length in ((0, 0), (65, 100), (1, 100), (99, 100),
                           (-1, 100), (120, 100), (0, 0)):
        assert score.advance(sample, length, None, 300) == .40
    assert score.advance(1, 100, None, .01) == .41


def test_distance_fade_is_smooth_and_independent_of_frame_rate():
    def approach(frames):
        score = IslandMusic()
        far = score.advance(0, 100, 1200, 0)
        for _ in range(frames):
            near = score.advance(0, 100, 0, .15 / frames)
        assert 0 < far < near < .40
        assert score.advance(0, 100, 0, 4) == pytest.approx(.40)
        return near

    assert approach(1) == pytest.approx(approach(9))


@pytest.mark.parametrize('chapter,sump,race', [
    (0, False, False), (1, False, False), (2, False, False),
    (3, True, False), (3, False, True),
])
def test_only_island_walk_attenuates_and_wrap_survives_scene_change(chapter, sump, race):
    clock = iter([1., 5., 9.])
    campaign = run_path(str(SITE/'stage.py'), init_globals=dict(
        UnifiedCampaign=object, onExit=None, MAP=3, STOPS={13: (1248, 576)},
        math=math, time=NS(monotonic=lambda: next(clock))))['SumpCampaign']
    c = campaign.__new__(campaign)
    c.score, c.music_time = IslandMusic(), 0.
    c.current, c.in_sump = 3, False
    c.island = NS(x=1056, y=320)  # 320 px from the well
    c.music_info = dict(true_sample=None, true_file_length=None)

    def gain():
        c.music_mix = NS(par=NS(gain=NS(eval=lambda: 0.)))
        c.update_music()
        return c.music_mix.par.gain

    assert gain() == pytest.approx(.40 * .58)
    c.music_info = dict(true_sample=[99], true_file_length=[100])
    c.island.x, c.island.y = 1248, 576
    assert gain() == pytest.approx(.40)
    c.current, c.in_sump, c.race = chapter, sump, NS(running=race)
    c.island.x, c.island.y = 0, 0
    c.music_info['true_sample'] = [1]
    assert gain() == pytest.approx(.41)


MusicMenu = run_path(str(SITE/'music.py'))['MusicMenu']


def test_drag_changes_limit_without_changing_the_current_loop(tmp_path):
    m = MusicMenu(tmp_path)
    m.visible = True
    m.adjust(1., 352, 180, True, set(), set())
    assert m.volume == .5
    m.adjust(1.1, 455, 260, True, set(), set())
    assert m.volume == .75
    m.adjust(1.2, 455, 260, False, set(), set())
    m.adjust(1.3, 110, 245, True, set(), set())
    assert m.volume == 0
    m.save()
    m = MusicMenu(tmp_path)
    assert m.limit == 75 and m.muted
    m.adjust(2., 0, 0, False, set(), {'0'})
    assert m.volume == .75
    score = IslandMusic()
    assert score.advance(99, 100, None, .01) * m.volume == pytest.approx(.30)
    assert score.advance(1, 100, None, .01) * m.volume == pytest.approx(.3075)


def test_buttons_keyboard_and_pad_repeat_and_clamp(tmp_path):
    m = MusicMenu(tmp_path)
    m.adjust(0., 80, 180, True, set(), set())
    assert m.limit == 99
    m.adjust(.1, 80, 180, True, set(), set())
    assert m.limit == 99
    m.adjust(.4, 80, 180, True, set(), set())
    assert m.limit == 98
    m.adjust(.5, 80, 180, False, set(), set())
    m.adjust(.6, 620, 180, True, set(), set())
    assert m.limit == 99
    for key in ('right', 'b6'):
        m.adjust(.7, 0, 0, False, {key}, {key})
        assert m.limit == 100
    m.adjust(.8, 0, 0, False, {'b5'}, {'b5'})
    assert m.limit == 99
    m.adjust(.9, 0, 0, False, set(), {'b4'})
    assert m.volume == 0.
    m.visible = True
    m.adjust(1., 550, 60, True, set(), set())
    assert not m.visible


def test_ignore_broken_music_preferences(tmp_path):
    path = tmp_path/'.runtime/music.json'
    path.parent.mkdir()
    for malformed in ('{', '[]', '{"limit": "zero"}'):
        path.write_text(malformed)
        assert MusicMenu(tmp_path).volume == 1.
