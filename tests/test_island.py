"""Overworld and one-page tutorial regressions. No TouchDesigner installation needed."""
import math
from tdmotion.island import Island, STOPS, ground
from tdmotion.primer import Primer
from tdmotion.storybook import BookInput


def place(world,i):
    world.x,world.y=STOPS[i]
    world.update({},set(),1/60)
    assert world.focus==i


def test_walk_and_zoom():
    w=Island()
    for i in range(100):
        w.update(dict(dx=1),set(),1/30)
    assert w.x>843 and not w.overview
    assert w.update({}, {'use'},1/60) is None
    for i in range(3):
        place(w,i)
        assert w.update({}, {'use'},.02)==i
        w.arrive(i,True)
    assert w.clears==7
    assert ground(836,562)[1]>=563
    assert ground(465,936)[1]<850


def test_side_activities_and_travel():
    w=Island()
    place(w,3)
    w.update({}, {'use'},.01)
    assert not w.stamps
    for _ in range(28):
        w.update({},set(),1/60)
    w.update({}, {'use'},.01)
    assert w.stamps==1
    place(w,4)
    w.update({}, {'use'},.01)
    w.update({}, {'use'},.01)
    assert not w.mode
    w.update({}, {'use'},.01)
    for _ in range(100):
        w.update({},set(),1/60)
    assert w.prompt()==24
    w.update({}, {'use'},.01)
    assert w.stamps==3
    place(w,5)
    for _ in range(90):
        w.update(dict(use=True),set(),1/60)
    assert w.stamps==7
    w.update({}, {'use'},.01)
    assert (w.x,w.y)==STOPS[3]
    for i in (6,7,8):
        place(w,i)
        w.update({}, {'use'},.01)
    w.arrive(0,False)
    assert w.stamps==63 and w.clears==0


def test_single_page_in_sequence():
    game=Primer()
    def hold(n,**buttons):
        for _ in range(n):
            game.advance(1/60, BookInput(**buttons))
    hold(45,move=1)
    assert game.lesson==1 and game.x<-5
    hold(26,move=1,jump=True)
    hold(60,move=1)
    assert game.lesson==2
    hold(24,attack=True)
    hold(55,move=1)
    assert game.lesson==3 and game.x<0.
    hold(24,move=1,dash=True)
    hold(60,move=1)
    assert game.lesson==4
    hold(40,throw=True)
    assert game.lesson==5 and not game.goal_ready
    hold(45,move=1)
    puzzle=game.planks
    assert puzzle.active and game.x<4.55
    # Q / L1 borrows the stick for the plank until the player releases it.
    puzzle.update(1/60,{}, {'journal'},None)
    puzzle.update(1/60,dict(use=True),set(),None)
    for index,axis in enumerate(('dx','dy')):
        for _ in range(120):
            if puzzle.cursor[index]>=puzzle.slots[0][index]:
                break
            puzzle.update(1/60,dict(use=True,**{axis:1}),set(),None)
    assert puzzle.aligned and not game.goal_ready
    puzzle.update(1/60,{},set(),None)
    hold(1)
    assert game.goal_ready and game.lesson==6
    hold(90,move=1)
    hold(1,interact=True)
    assert game.finished and game.page==0
    hold(6,reset=True)
    assert not game.finished and game.lesson==0 and math.isclose(game.x,-6.8)
