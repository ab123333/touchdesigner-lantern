"""Controller replay for Sump, usable from a TD DAT or ordinary Python.

The caller owns the clock. Start from a new game with yaw zero and call
`s.advance(1 / 30, buttons)` once per dict yielded by `walk(s)`.
"""


def walk(s, *, east_detour=True, collect=False):
    """Open both valves, try the shortcuts, descend through the shaft and exit.

    Set collect=True to visit all three side rooms for their tool cases.
    All movement is driven by regular input. Timeouts include the current
    coordinates and prompt so the same script can diagnose a blocked TD run.
    """
    def fail(message):
        raise RuntimeError(
            f'{message} at ({s.x:.2f}, {s.y:.2f}, {s.z:.2f}), '
            f'prompt={s.prompt}, motion={s.motion!r}, falls={s.falls}'
        )

    def settle(height):
        for _ in range(720):
            if not s.motion and s.grounded and abs(s.y-height) < .25:
                return
            yield {}
        fail(f'Waiting for landing at y={height}')

    def go(x, z, *, jump=False, collapse=False):
        jumped = False
        for _ in range(1200):
            if collapse and (s.motion or s.y < -5.25):
                break
            dx, dz = x-s.x, z-s.z
            distance = (dx*dx+dz*dz)**.5
            if distance < .17:
                break
            buttons = {'dx': dx/distance, 'dy': -dz/distance}
            if jump and not jumped and s.x <= -8.4:
                buttons['accept'] = True
                jumped = True
            yield buttons
        else:
            fail(f'Walking to x={x}, z={z}')
        yield {}  # release motion and allow proximity prompts to refresh
        if collapse:
            yield from settle(-10.)

    def use(prompt, height=None):
        # If a crate happens to be within reach, collect it first.
        if prompt != 9 and s.prompt == 9:
            yield {'use': True}
            yield {}
        if s.prompt != prompt:
            fail(f'Expected prompt {prompt}')
        yield {'use': True}
        yield {}
        if height is not None:
            yield from settle(height)

    yield from go(0., 0.)
    yield from go(-20., 0., jump=True)
    if collect:
        yield from go(-22.6, -2.7)
        yield from use(9)
    yield from go(-20., 1.5)
    yield from use(3, -5.)
    yield from go(-20., 16.)
    yield from use(4)                      # west valve
    if collect:
        yield from go(-11.5, 16.)
        yield from go(-11.5, 20.)
        yield from use(9)
        yield from go(-11.5, 16.)

    yield from go(0., 16.)
    yield from use(7, 0.)
    yield from go(0., 8.)
    yield from use(5)                      # unlock west passage from the far side
    yield from go(0., 16.)
    yield from use(7, -5.)
    yield from go(18., 16., collapse=True)
    yield from go(18., 0.)
    yield from use(4)                      # east valve

    if east_detour:
        yield from go(16., -2.6)
        yield from use(2, 0.)
        # The upper ladder ends on the south lip of an open shaft.
        # Use the east walkway in both directions, away from the hole.
        yield from go(18., -4.)
        yield from go(18., 0.)
        yield from go(8., 0.)
        yield from use(5)                  # open east passage, then retrace steps
        yield from go(18., 0.)
        yield from go(18., -4.)
        yield from go(16., -4.)
        yield from use(3, -10.)
        yield from go(18., 0.)

    if collect:
        yield from go(9., 0.)
        yield from go(9., -4.)
        yield from use(9)
        yield from go(9., 0.)
    yield from go(0., 0.)
    yield from go(0., -10.)
    yield from use(7, -15.)
    yield from go(0., -15.)
    yield from use(12)
    yield from go(0., -19.)
    if hasattr(s,'in_foundry'):
        yield from descent(s)
    else:
        yield from use(13)
    if not s.won:
        fail('Exit did not complete the level')


def descent(s):
    """Continue from the two-valve gate, with no teleports or state changes."""
    import math

    def move(x,z):
        dx,dz=x-s.x,z-s.z
        size=math.hypot(dx,dz)
        if size<.15:return {}
        u,v=math.cos(s.yaw),math.sin(s.yaw)
        return dict(dx=(dx*u-dz*v)/size,dy=-(dz*u+dx*v)/size)

    def go(x,z,y,*,jump=False):
        # Face the destination through the normal relative-look path. Looking
        # down is useful for spotting the ledge immediately below the feet.
        yaw=math.atan2(x-s.x,z-s.z)
        pitch=.54 if y> -32.75 else .35
        yield dict(look_x=math.remainder(yaw-s.yaw,math.tau)/s.MOUSE_RADIANS,
                   look_y=(pitch-s.pitch)/s.MOUSE_RADIANS)
        for i in range(480):
            b=move(x,z)
            if not b and s.grounded and abs(s.y-y)<.06:break
            if jump and i==0:b['accept']=True
            yield b
        else:raise AssertionError(('missed landing',x,y,z,s.x,s.y,s.z,s.falls,s.prompt))
        yield {}

    def use(code):
        assert s.prompt==code,(code,s.prompt,s.x,s.y,s.z)
        yield {'use':True}
        yield {}

    def steam(west):
        # Cross on the exhaust stroke. Wait out both shots on the west pipe.
        start=s.clock
        for _ in range(720):
            if s.clock-start>5.5:break
            t=(s.clock+1.2*int(west))%(4.9 if west else 4.1)
            if (2. if west else 1.16) < t < 3.:return
            yield {}
        raise AssertionError('no safe crossing')

    if not s.lit:yield {'torch':True}
    yield from go(0.,-21.51,-15.)
    yield from go(6.48,-21.51,-16.65)
    yield from go(6.91,-25.35,-18.35)
    yield from steam(False)
    yield from go(7.3,-27.62,-18.35)
    yield from go(7.3,-31.89,-19.95,jump=True)
    yield from go(7.1,-35.7,-21.6)
    yield from go(6.5,-38.84,-23.25)
    yield from go(4.65,-38.84,-23.25)
    yield from use(24 if len(s.found)==3 else 18)
    yield from go(-5.1,-38.84,-26.45)
    yield from go(-6.98,-38.84,-26.45)
    yield from go(-7.7,-35.68,-28.)
    yield from steam(True)
    yield from go(-7.7,-33.30,-28.)
    yield from go(-7.7,-28.7,-29.55,jump=True)
    yield from go(-7.7,-23.16,-31.2)
    yield from go(1.72,-23.16,-32.75)
    yield from use(19)
    for _ in range(45):yield {}
    yield from go(.0,-23.43,-32.75)
    yield from go(.0,-26.45,-32.75)
    reader=None
    if hasattr(s.boss,'duel'):
        from tools.court.trial import Reader
        reader=Reader()
    for i in range(1800 if reader is None else 8400):
        f=s.boss
        if not f.alive and s.action=='idle':break
        if reader is not None:
            yield reader.play(s,f)
            continue
        dist=math.hypot(f.x-s.x,f.z-s.z)
        b=move(f.x,f.z) if dist>1.72 else {}
        b.update(lock=s.locked<0 and f.alive and i%4==0,
                 guard=f.action=='attack',heavy=s.counter>0. and s.action=='idle')
        yield b
    else:raise AssertionError(('duel',s.hp,s.boss.hp,s.boss.action,s.deaths,s.x,s.z))
    yield from go(0.,-35.38,-32.75)
    yield from use(23)
    # The chime is measured in game time. A 135-frame timeout expired
    # halfway through the animation at 120 Hz.
    start=s.clock
    for _ in range(720):
        if s.won:return
        if s.clock-start>4.5:break
        yield {}
    raise AssertionError(('bell did not sound',s.clock-start,s.prompt,s.ringing))
