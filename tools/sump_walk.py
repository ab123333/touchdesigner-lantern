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
    yield from use(13)
    if not s.won:
        fail('Exit did not complete the level')
