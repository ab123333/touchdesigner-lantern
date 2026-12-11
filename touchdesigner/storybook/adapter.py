"""Script CHOP adapter. The installer prepends the movement and book modules."""
import json
import time


def _value(node, name):
    channel = node[name] if node is not None else None
    return float(channel[0]) if channel is not None and len(channel) else 0.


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
    values = BookInput(move=move, aim=aim, jump=button(g.par.Jumpbutton.eval()) or key('z'),
                       dash=button(g.par.Dashbutton.eval()) or button('b6') or key('x'),
                       attack=button(g.par.Attackbutton.eval()) or key('c'),
                       reset=button('b10') or key('r'), throw=button('b4') or key('v'),
                       interact=key('e') or button('p1_Y'))
    return values, connected


class CameraHand:
    def __init__(self):
        self.arrival = self.sample = self.last_wrist = None

    def read(self, source, now):
        stamp = source.fetch('hand_pose_arrived', None) if source is not None else None
        if stamp is None or not 0 <= now - stamp < .25:
            self.arrival = self.sample = self.last_wrist = None
            return None
        if self.arrival == stamp:
            return self.sample
        self.arrival, self.sample = stamp, None
        try:
            packet = json.loads(source.op('hand_results').text)
            data = packet.get('handResults', packet.get('gestureResults', {}))
            aspect = packet['resolution']['width'] / packet['resolution']['height']
            points = data['landmarks'][0]
            wrist, thumb, index, knuckle = [(points[i]['x'], points[i]['y']) for i in (0, 4, 8, 9)]
            def distance(a, b):
                return math.hypot((a[0]-b[0])*aspect, a[1]-b[1])
            palm = distance(wrist, knuckle)
            if palm < .025 or not all(0 <= v <= 1 for pt in (wrist, thumb, index, knuckle) for v in pt):
                self.last_wrist = None
                return None
            # Re-arm on a distant replacement hand instead of teleporting a held piece.
            if self.last_wrist is None or distance(wrist, self.last_wrist) < .44:
                self.sample = (*thumb, *index, distance(thumb,index)/palm)
            self.last_wrist = wrist
        except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError):
            self.last_wrist = None
        return self.sample


class PaperPieces:
    def __init__(self):
        self.positions = [[-4.8, 0.], [1.65, 0.]]
        self.held = self.hover = -1
        self.armed = self.closed = False
        self.offset = (0., 0.)

    def update(self, hand, state, dt):
        self.hover = -1
        visible = hand is not None and state['camera_settle'] >= .9999 and not (state['turning'] or state['finished'])
        tx, ty, ix, iy, ratio = hand if visible else (0., 0., 0., 0., 1.)
        if visible:
            # Intersect the settled book camera ray with the movable pieces' plane.
            z = -.45
            focus = 3.03 * math.tanh(.42*(state['x']+.82))
            x = focus + ((tx+ix)*.5-.5)*10.60*(1.+.011*z)
            y = (1.-(ty+iy)*.5-.165)*5.9625*(1.+.011*z)-.29*z-.037-.41
            distances = [math.hypot(x-px,y-py) for px,py in self.positions]
            nearest = distances.index(min(distances))
            if distances[nearest] <= .52:
                self.hover = nearest
            if ratio >= .55:
                self.armed, self.closed, self.held = True, False, -1
            elif ratio <= .31 and not self.closed:
                self.closed = True
                if self.armed and self.hover >= 0:
                    self.held = self.hover
                    px, py = self.positions[self.held]
                    self.offset = (px-x, py-y)
                self.armed = False
            if self.held >= 0:
                self.positions[self.held] = [max(-7.8,min(7.8,x+self.offset[0])),
                                             max(0.,min(5.9,y+self.offset[1]))]
        else:
            self.held = -1
            self.armed = self.closed = False
        for i, pos in enumerate(self.positions):
            if self.held != i:
                pos[1] = max(0., pos[1]-dt*5.5)
        return dict(thumb_x=tx, thumb_y=ty, index_x=ix, index_y=iy, fingers=float(visible),
                    pinch=float(self.closed), held_piece=self.held, hover_piece=self.hover,
                    piece0_x=self.positions[0][0], piece0_y=self.positions[0][1],
                    piece1_x=self.positions[1][0], piece1_y=self.positions[1][1])


_hand = CameraHand()

_game = StorybookGame()
_last_time = None
_last_frame = None
_channels = {}


def step_book(dt, controls, connected=False, hand=None):
    """Shared by the live CHOP and deterministic native playback checks."""
    result = _game.advance(dt, controls)
    if getattr(_game, '_piece_page', None) != result['page'] or controls.reset or not hasattr(_game, '_pieces'):
        _game._pieces = PaperPieces()
        _game._piece_page = result['page']
    result.update(_game._pieces.update(hand, result, dt))
    result.update(connected=float(connected), camera_tracking=0.,
                  boss_tracking=0.,
                  input_move=controls.move, input_jump=float(controls.jump),
                  input_attack=float(controls.attack), input_dash=float(controls.dash),
                  input_raise=0., input_spread=0.,
                  input_low=0., input_throw=float(controls.throw),
                  stage=result['page'] + 1, stage_clear=result['finished'],
                  boss_hp=0., boss_phase=0., boss_flash=0.)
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
        hand = _hand.read(op('/project1/MediaPipe'), now) if bool(g.par.Active) else None
        _channels = step_book(dt, controls, connected, hand)
        _last_frame, _last_time = frame, now
    scriptOp.clear()
    scriptOp.numSamples = 1
    for name, value in _channels.items():
        scriptOp.appendChan(name)[0] = float(value)
