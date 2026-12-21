"""Drive the Sump detours with ordinary controls, starting at the south entrance."""


def walk_routes(s, *, west=True, east=True):
    """Yield one input per frame, with no teleports or state changes from the driver.

    Run on the traversal model, yaw north, step at 30 Hz. In a partial run
    stop at the locked gate. No imports are needed for a TD replay.
    """
    def go(x,z,*,jump=False,drop=False):
        for _ in range(700):
            if drop and (s.motion or s.y < -5.2):
                yield from landed(-10)
                return
            dx,dz = x-s.x,z-s.z
            if max(abs(dx),abs(dz)) < .17:
                yield {}
                return
            launch = jump and s.x < -8.35
            if launch:
                jump = False
            # Digital WASD inputs only, even for correcting a small overshoot.
            yield dict(dx=int(dx>=.17)-int(dx<=-.17),
                       dy=int(dz<=-.17)-int(dz>=.17),accept=launch)
        raise AssertionError((x,z,s.x,s.y,s.z,s.prompt))

    def landed(y):
        for _ in range(260):
            if not s.motion and s.grounded and abs(s.y-y)<.1:
                return
            yield {}
        raise AssertionError((s.x,s.y,s.z,s.motion))

    def use(prompt,y=None):
        assert s.prompt == prompt,(s.x,s.y,s.z,s.prompt)
        yield {'use':True}
        yield {}
        if y is not None:
            yield from landed(y)

    yield from go(0,0)
    yield from go(-13,0,jump=True)
    yield from go(-13,7)
    yield from use(3,-5)
    yield from go(-13,12)
    yield from go(-13,16)
    if west:
        # Take the original west shaft in reverse to prove the loop closes.
        yield from go(-20,16)
        yield from use(4)
        yield from go(-20,5)
        yield from use(2,0)
        yield from go(-20,0)
        yield from go(-13,0)
        yield from go(-13,7)
        yield from use(3,-5)
        yield from go(-13,16)
    yield from go(0,16)
    if not west:
        yield from go(4.8,16)
        return
    yield from go(18,16,drop=True)
    yield from go(18,14)
    yield from go(14.4,14)
    yield from go(14.4,3)
    yield from go(18,3)
    yield from go(18,0)
    if not east:
        yield from go(13,0)
        return
    yield from use(4)
    yield from go(8,0)
    yield from go(8,7)
    yield from go(5,7)
    yield from go(0,7)
    yield from go(0,0)
    yield from go(0,-10)
    yield from use(7,-15)
    yield from go(0,-15)
    yield from use(12)
    yield from go(0,-19)
    yield from use(13)


def test_all_three_detours_and_fall():
    from tdmotion.sump import SumpGame
    for fps in (15,30,60):
        s = SumpGame()
        ladders = []
        visits = set()
        for b in walk_routes(s):
            assert all(v in (-1,0,1) for v in b.values())
            if b.get('use') and s.prompt in (2,3):
                ladders.append(s.focus)
            s.advance(1/fps,b)
            if s.y < -5.1:
                assert s.broken and s.west
            if s.y < -10.1:
                assert s.east
            for xyz in ((-13,-5,12),(14.4,-10,8),(5,-10,7)):
                x,y,z = xyz
                if abs(x-s.x)<.25 and abs(y-s.y)<.1 and abs(z-s.z)<.25:
                    visits.add(xyz)
        assert len(visits) == 3
        assert ladders == [22,20,22]
        assert s.won and s.broken and s.falls == 0


def test_new_routes_do_not_skip_valves():
    from tdmotion.sump import SumpGame
    for west,expected in [(False,10),(True,11)]:
        s = SumpGame()
        for b in walk_routes(s,west=west,east=False):
            s.advance(1/30,b)
        assert s.prompt == expected
        for _ in range(25):
            s.advance(1/30,dict(use=True,dash=True,dx=-1 if west else 1))
        assert (s.x>12 if west else s.x<6)
        assert s.broken == west and not s.won


def test_service_ladder_can_be_climbed_back():
    from tdmotion.sump import SumpGame
    s = SumpGame()
    for b in walk_routes(s):
        s.advance(1/30,b)
        if not s.motion and s.prompt == 2 and s.focus == 22:
            break
    assert s.y == -5
    s.advance(1/30,{})
    s.advance(1/30,{'use':True})
    for _ in range(60):
        s.advance(1/30,{})
    assert s.grounded and (s.x,s.y,s.z) == (-13,0,7)
    assert s.prompt == 3 and s.focus == 22
