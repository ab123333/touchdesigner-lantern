"""PLAY-relative input with no desktop pointer access or running TD required."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest


path = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/sump/mouse.py'
spec = importlib.util.spec_from_file_location('sump_mouse', path)
mouse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mouse)


class FakeViewer:
    def __init__(self):
        self.view = (22, 640, 360)
        self.point = (96, 300)
        self.warps = []

    def foreground(self):
        return self.view

    def center(self, view):
        self.warps.append(view)
        self.point = view[1:]
        return True

    def position(self):
        return self.point


@pytest.fixture
def rig():
    # Exercise the TD-independent part of the viewer controller.
    control = mouse.SumpMouse.__new__(mouse.SumpMouse)
    control.view = None
    events = {}
    control.click = SimpleNamespace(fetch=events.get, store=events.__setitem__)
    control.window = FakeViewer()

    class Params:
        _cursor = 'pointer'

        @property
        def cursor(self):
            return SimpleNamespace(eval=lambda: self._cursor)

        @cursor.setter
        def cursor(self, value):
            self._cursor = value

    control.panel = SimpleNamespace(par=Params())
    return control


def click(control):
    control.click.store('clicked', mouse._time.monotonic())


def test_click_once_then_continuous_motion_without_double_counting(rig):
    assert rig.sample(True) == (0, 0)
    assert not rig.window.warps
    click(rig)
    assert rig.sample(True) == (0, 0)
    assert rig.panel.par.cursor.eval() == 'invisible'
    for x, y in [(12, -22), (-4, 18), (46, 0)]:
        rig.window.point = (640+x, 360+y)
        assert rig.sample(True) == (x, y)
        assert rig.sample(True) == (0, 0)
    assert len(rig.window.warps) == 4


@pytest.mark.parametrize('enabled,view', [
    (False, (22, 640, 360)),   # map, island or inactive level
    (True, None),              # Alt, minimized or another app
    (True, (23, 640, 360)),    # replaced viewer
])
def test_release_never_moves_the_pointer_and_requires_a_fresh_click(rig, enabled, view):
    click(rig)
    rig.sample(True)
    rig.window.point = (720, 430)
    rig.window.view = view
    assert rig.sample(enabled) == (0, 0)
    assert rig.panel.par.cursor.eval() == 'pointer'
    rig.window.view = (22, 640, 360)
    assert rig.sample(True) == (0, 0)
    assert len(rig.window.warps) == 1
    click(rig)
    assert rig.sample(True) == (0, 0)
    assert len(rig.window.warps) == 2


def test_resize_reanchors_and_clicks_during_map_are_consumed(rig):
    click(rig)
    rig.sample(False)
    rig.sample(True)
    assert not rig.window.warps
    click(rig)
    rig.sample(True)
    rig.window.view = (22, 810, 450)
    assert rig.sample(True) == (0, 0)
    assert rig.window.point == (810, 450)
    rig.window.point = (815, 449)
    assert rig.sample(True) == (5, -1)
