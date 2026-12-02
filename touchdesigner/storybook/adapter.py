"""Script CHOP adapter. The installer prepends the movement and book modules."""
import json
import time


def pose_gestures(points, aspect=16 / 9):
    """Return tracked, raised, open and low from normalized image landmarks."""
    if len(points) < 25:
        return False, 0., 0., 0.

    def visible(index):
        p = points[index]
        return (min(p.get('visibility', 1.), p.get('presence', 1.)) >= .45
                and math.isfinite(p['x']) and math.isfinite(p['y']))

    if not all(visible(i) for i in (11, 12)):
        return False, 0., 0., 0.
    shoulders = [points[11], points[12]]
    width = abs(shoulders[0]['x'] - shoulders[1]['x']) * aspect
    if width < .045:
        return False, 0., 0., 0.

    def ramp(x, lower, upper):
        return max(0., min(1., (x - lower) / (upper - lower)))

    visible_sides = [i for i in (0, 1) if visible(15 + i)]
    heights = [(shoulders[i]['y'] - points[15 + i]['y']) / width for i in visible_sides]
    if not heights:
        return False, 0., 0., 0.
    raised = ramp(max(heights), .12, .62)
    low = ramp(-min(heights), .30, .88) * (1. - raised)
    spread = 0.
    if len(heights) == 2:
        # Independently extend both arms outwards; a sideways lean cannot open the bridge.
        sign = 1 if shoulders[0]['x'] > shoulders[1]['x'] else -1
        outreaches = [(points[15 + i]['x'] - shoulders[i]['x']) * (1 - 2*i)
                      * sign * aspect / width for i in (0, 1)]
        horizontal = 1. - ramp(max(abs(h) for h in heights), .68, 1.18)
        spread = ramp(min(outreaches), .22, .76) * horizontal
    return True, raised, spread, low


def _value(node, name):
    channel = node[name] if node is not None else None
    return float(channel[0]) if channel is not None and len(channel) else 0.


class CameraPose:
    def __init__(self):
        self.arrival = None
        self.sample = False, 0., 0., 0.

    def read(self, source, now):
        arrived = source.fetch('retarget_pose_arrived', None) if source is not None else None
        if arrived is None or not 0. <= now - arrived < .45:
            self.arrival = None
            return False, 0., 0., 0.
        if arrived != self.arrival:
            self.arrival = arrived
            try:
                packet = json.loads(source.op('pose_results').text)
                people = packet['poseResults']['landmarks']
                resolution = packet.get('resolution') or {}
                aspect = resolution.get('width', 1280) / (resolution.get('height') or 720)
                self.sample = pose_gestures(people[0], aspect) if people else (False, 0., 0., 0.)
            except (ValueError, KeyError, IndexError, TypeError):
                self.sample = False, 0., 0., 0.
        return self.sample


def read_controls(g, now):
    pad, keyboard = g.op('dualsense_raw'), g.op('keyboard')
    connected = _value(pad, 'connected') > .5
    def button(name):
        return connected and _value(pad, name) > .5
    def key(name):
        return bool(g.par.Keyboard) and _value(keyboard, 'k' + name) > .5
    threshold = min(.9, max(0., float(g.par.Deadzone)))
    move = deadzone(_value(pad, 'lx'), threshold) if connected else 0.
    aim = deadzone(_value(pad, 'ly'), threshold) if connected else 0.
    if bool(g.par.Invertattacky):
        aim = -aim
    if key('a') or key('d'):
        move = float(key('d')) - float(key('a'))
    if key('w') or key('s'):
        aim = float(key('w')) - float(key('s'))
    tracked, raised, spread, low = _camera.read(op('/project1/MediaPipe'), now)
    manual_pose = key('j'), key('k'), key('l')
    pad_pose = (button('b5') and not tracked and not any(manual_pose)
                and not _game.goal_ready and _game.turn_elapsed is None and not _game.finished)
    if any(manual_pose):
        raised, spread, low = manual_pose
    elif pad_pose:
        spread = _game.page == 1
        low = _game.page == 2 and not (_game.mask & 1)
        raised = not (spread or low)
    values = BookInput(move=move, aim=aim, jump=button(g.par.Jumpbutton.eval()) or key('z'),
                       dash=button(g.par.Dashbutton.eval()) or button('b6') or key('x'),
                       attack=button(g.par.Attackbutton.eval()) or key('c'),
                       reset=button('b10') or key('r'), throw=button('b4') or key('v'),
                       raised=raised, spread=spread, low=low, tracked=tracked,
                       manual=any(manual_pose) or pad_pose, pad_pose=pad_pose)
    return values, connected


_game = StorybookGame()
_camera = CameraPose()
_last_time = None
_last_frame = None
_channels = {}
_tracker_mix = 0.


def guide_angles(page, high, elapsed):
    """Local arm pitch for a paper pull-tab demonstration, verified against Y Bot FK."""
    # Rise into the gesture, pause for imitation, and return gently to rest.
    wave = (1. - math.cos(elapsed * 2. * math.pi / 4.8)) * .5
    reach = min(1., wave * 1.7)
    reach = reach * reach * (3. - 2. * reach)
    rest = (49., 10., 49., 10.)
    target = ((-44., -31., 57., 9.) if page == 0 or (page == 2 and high)
              else (1., -3., 1., -3.) if page == 1 else (70., 8., 70., 8.))
    return tuple(a + (b - a) * reach for a, b in zip(rest, target))


def paper_rotation(segment, axis):
    # The Script CHOP reads raw camera packets only. Bones consume its result
    # in one direction, so evaluating skinning never recooks its own inputs.
    state = op('/project1/knight_game/game_state')
    side = 'left' if segment.startswith('Left') else 'right'
    is_upper = segment.endswith('Arm') and not segment.endswith('ForeArm')
    if axis == 'rx':
        angle = _value(state, 'guide_' + side + ('_arm' if is_upper else '_elbow'))
    elif axis == 'rz' and is_upper:
        angle = 11.61 if side == 'left' else -11.61
    else:
        angle = 0.
    mix = _value(state, 'guide_tracking')
    if mix <= 0.:
        return angle
    live = _value(op('/project1/null_retarget'), 'mixamorig_' + segment + '_' + axis)
    delta = (live - angle + 180.) % 360. - 180.
    return angle + mix * delta


def step_book(dt, controls, connected=False):
    """Shared by the live CHOP and deterministic native playback checks."""
    global _tracker_mix
    result = _game.advance(dt, controls)
    _tracker_mix = approach(_tracker_mix, float(controls.tracked), 5. * dt)
    guide = guide_angles(result['page'], result['bell_high'], result['book_time'])
    result.update(guide_tracking=_tracker_mix, guide_left_arm=guide[0], guide_left_elbow=guide[1],
                  guide_right_arm=guide[2], guide_right_elbow=guide[3])
    result.update(connected=float(connected), camera_tracking=float(controls.tracked),
                  manual_pose=float(controls.manual), pad_pose=float(controls.pad_pose),
                  boss_tracking=float(controls.tracked),
                  input_move=controls.move, input_jump=float(controls.jump),
                  input_attack=float(controls.attack), input_dash=float(controls.dash),
                  input_raise=float(controls.raised), input_spread=float(controls.spread),
                  input_low=float(controls.low), input_throw=float(controls.throw),
                  stage=result['page'] + 1, stage_clear=result['finished'],
                  boss_hp=30., boss_phase=0., boss_flash=0., boss_x=5.35)
    return result


def onCook(scriptOp):
    global _last_frame, _last_time, _channels
    frame = absTime.frame
    if frame != _last_frame:
        now = time.monotonic()
        g = scriptOp.parent()
        controls, connected = read_controls(g, now)
        dt = 1 / 60 if _last_time is None else min(.1, max(0., now - _last_time))
        if not bool(g.par.Active):
            dt = 0.
            controls = BookInput()
        _channels = step_book(dt, controls, connected)
        _last_frame, _last_time = frame, now
    scriptOp.clear()
    scriptOp.numSamples = 1
    for name, value in _channels.items():
        scriptOp.appendChan(name)[0] = float(value)
