"""Little Folk: shared screen-coordinate collision and cooperative puzzle state."""
if 'PlankPuzzle' not in globals():
    from .planks import PlankPuzzle
from dataclasses import dataclass
import json
import math
import time
from pathlib import Path

GROUND = 640.
TRAY_LOW, TRAY_HIGH = 478., 427.
TRAY_LEFT, TRAY_RIGHT = 620., 791.
SHELF_LEFT, SHELF_RIGHT = 795., 1247.
STEPS = ((36., 188., 563.), (128., 295., 503.), (252., 438., 462.))
PIN, WEDGE, DOOR = 184., 835., 1214.
TEACH_BOLT, EXIT_BOLT = (1042., 298.), (1165., 169.)
SHADOW_SCALE = 1.60
SHADOW_OFFSET = (-190., -106.)
SHADOW_HAND = (45., -96.)
HOLD = .88


def clamp(value, low=0., high=1.):
    return max(low, min(high, value))


def approach(value, target, amount):
    return value + clamp(target-value, -amount, amount)


@dataclass
class Input:
    move: float = 0.
    down: float = 0.
    jump: bool = False
    interact: bool = False
    reset: bool = False


class Game:
    def __init__(self):
        self.x, self.y, self.vy, self.face = 76., GROUND, 0., 1.
        self.support = 'floor'
        self.phase = 0
        self.planks = PlankPuzzle(attic=True)
        self.drawer = self.hold = self.grab = self.fold = self.clock = self.step_cycle = 0.
        self.tray = TRAY_LOW
        self.lamp_x, self.lamp_y = 302., 300.
        self.jump_held = self.interact_held = self.reset_held = False
        self.failure = 0.
        self.ready = False

    def close(self, x, y, radius=42.):
        return bool(self.support) and abs(self.x-x) <= radius and abs(self.y-y) < 6.

    def surfaces(self):
        yield 'floor', 23., 1257., GROUND
        if self.phase >= 2:
            for index, (left, right, y) in enumerate(STEPS):
                yield 'drawer'+str(index), left, right, y
            for i in range(2):
                if self.planks.mask & (1<<i):
                    yield 'plank'+str(i),438.+i*91.,529.+i*91.,478.
            yield 'tray', TRAY_LEFT, TRAY_RIGHT, self.tray
        yield 'shelf', SHELF_LEFT, SHELF_RIGHT, TRAY_HIGH

    def shadow_hand(self):
        hand_x = self.x + self.face*SHADOW_HAND[0]
        hand_y = self.y + SHADOW_HAND[1]
        return (self.lamp_x + SHADOW_SCALE*(hand_x-self.lamp_x)+SHADOW_OFFSET[0],
                self.lamp_y + SHADOW_SCALE*(hand_y-self.lamp_y)+SHADOW_OFFSET[1])

    def aim_at(self, bolt):
        if not self.close(self.x, TRAY_HIGH) or self.support != 'shelf' or self.x <= self.lamp_x+25:
            return False
        shadow_x, shadow_y = self.shadow_hand()
        return abs(shadow_x-bolt[0]) < 40. and abs(shadow_y-bolt[1]) < 30.

    def move(self, dt, ctrl, jump):
        if self.phase != 7:
            self.x = clamp(self.x + ctrl.move*180.*dt, 30., 1237.)
        if not self.planks.complete:
            self.x = min(432.,self.x)
        if abs(ctrl.move) > .03 and self.phase != 7:
            self.face = 1. if ctrl.move > 0 else -1.
            self.step_cycle += dt*13.
        if jump and self.support and self.phase != 7:
            self.vy, self.support = -451., None
        if self.support:
            for name, left, right, y in self.surfaces():
                if name == self.support and left-6. <= self.x <= right+6.:
                    self.y = y
                    return
            self.support = None
        old_y = self.y
        self.vy += 960.*dt
        self.y += self.vy*dt
        if self.vy < 0.:
            return
        landings = [(y, name) for name, left, right, y in self.surfaces()
                    if left-6. <= self.x <= right+6. and old_y-.15 <= y <= self.y]
        if landings:
            self.y, self.support = min(landings)
            self.vy = 0.
            if self.phase >= 5 and self.support == 'floor':
                self.x, self.y, self.support = 825., TRAY_HIGH, 'shelf'

    def advance(self, dt, ctrl):
        dt = clamp(dt, 0., .05)
        jump = ctrl.jump and not self.jump_held
        interact = ctrl.interact and not self.interact_held
        reset = ctrl.reset and not self.reset_held
        self.jump_held, self.interact_held, self.reset_held = ctrl.jump, ctrl.interact, ctrl.reset
        if reset:
            self.__init__()
            self.reset_held = True
            return
        if self.planks.active:
            ctrl,jump,interact=Input(),False,False
        self.clock += dt
        self.failure = max(0., self.failure-dt)
        if self.phase == 9:
            self.fold = clamp(self.fold+dt/1.08)
            return

        if self.phase == 0:
            if interact and self.close(PIN, GROUND):
                self.phase, self.hold = 1, 0.
        elif self.phase == 1:
            self.drawer = approach(self.drawer, 1., dt*1.5)
            self.hold = self.drawer*HOLD
            if self.drawer >= 1.:
                self.phase = 2
        elif self.phase == 2 and self.planks.complete and self.support == 'tray' and self.close(685., self.tray, 62.) and interact:
            self.phase, self.hold = 3, 0.
        elif self.phase == 3:
            self.hold = self.hold+dt if self.support == 'tray' else 0.
            if self.hold >= HOLD:
                self.phase = 4
        elif self.phase == 4:
            self.tray = approach(self.tray, TRAY_HIGH, 88.*dt)
            if self.tray == TRAY_HIGH and interact and self.close(WEDGE, TRAY_HIGH):
                self.phase = 5
        elif self.phase == 5:
            self.lamp_x = approach(self.lamp_x, 365., dt*172.)
            self.lamp_y = approach(self.lamp_y, 210., dt*132.)
            if interact and self.aim_at(TEACH_BOLT):
                self.phase = 6
        elif self.phase == 6:
            # Lower the light to raise the shadow. The player aligns it horizontally.
            self.lamp_y = approach(self.lamp_y, 424., dt*132.)
            if interact and self.aim_at(EXIT_BOLT):
                self.phase, self.grab = 7, 0.
        elif self.phase == 7:
            if interact:
                self.phase, self.grab = 6, 0.
            else:
                self.grab = clamp(self.grab+dt*max(0., ctrl.down-.28)*2.45)
                if self.grab >= 1.:
                    self.phase = 8
        elif self.phase == 8 and self.close(DOOR, TRAY_HIGH, 28.):
            self.phase = 9

        if self.phase <= 2:
            self.tray = approach(self.tray, TRAY_LOW, 88.*dt)
        self.move(dt, ctrl, jump)
        if self.phase==2 and self.support=='drawer2' and self.x>=277.:
            self.planks.start(self.x)
        self.ready = (self.close(PIN, GROUND) if self.phase==0 else
                      self.support=='tray' and self.close(685., self.tray, 62.) if self.phase==2 else
                      self.tray==TRAY_HIGH and self.close(WEDGE,TRAY_HIGH) if self.phase==4 else
                      self.aim_at(TEACH_BOLT) if self.phase==5 else
                      self.aim_at(EXIT_BOLT) if self.phase==6 else False)

    def channels(self):
        return dict(x=self.x,y=self.y,face=self.face,walk=self.step_cycle,
                    drawer=self.drawer,tray=self.tray,phase=self.phase,close=self.ready,
                    lamp_x=self.lamp_x,lamp_y=self.lamp_y,grab=self.grab,fold=self.fold,
                    time=self.clock,camera=float(self.planks.visible>0 and not self.planks.manual and self.planks.active),lean=0.,
                    bob=0.,vx=0.,grounded=float(bool(self.support)),
                    attack=0.,attack_dir=0.,attack_phase=0.,fail=self.failure,
                    raise_hold=clamp(self.hold/HOLD))


_game = Game()
_last_frame = None
_last_time = None
_channels = {}


def update_frame(scriptOp):
    global _last_frame, _last_time, _channels
    if _last_frame != absTime.frame or not _channels:
        now = time.monotonic()
        dt = min(.035,now-_last_time) if _last_time is not None else 1./60.
        _last_frame, _last_time = absTime.frame, now
        g = scriptOp.parent()
        keys, pad = g.op('keyboard'),g.op('dualsense_raw')
        def value(node, name):
            channel = node[name]
            return float(channel[0]) if channel is not None else 0.
        def key(name):
            return bool(g.par.Keyboard) and value(keys,'k'+name) > .5
        def button(name):
            return value(pad,'connected')>.5 and value(pad,name)>.5

        move = value(pad,'lx') if value(pad,'connected')>.5 else 0.
        aim = value(pad,'ly') if value(pad,'connected')>.5 else 0.
        if bool(g.par.Invertattacky):
            aim = -aim
        move = 0. if abs(move)<.15 else move
        if key('a') or key('d'):
            move = float(key('d'))-float(key('a'))
        controls = Input(move,max(-aim,float(key('s'))),
                         key('z') or button(g.par.Jumpbutton.eval()),
                         key('e') or button(g.par.Attackbutton.eval()),
                         key('r'))
        _game.advance(dt,controls)
        _channels = _game.channels()

running = False


def restart():
    global _channels, _last_time, _last_frame
    _last_frame = _last_time = None
    global _game
    _game = Game()
    _channels = _game.channels()


def onCook(scriptOp):
    if not _channels:
        restart()
    if running and bool(scriptOp.parent().par.Active):
        update_frame(scriptOp)
    scriptOp.clear()
    scriptOp.numSamples = 1
    for name, value in _channels.items():
        scriptOp.appendChan(name)[0] = float(value)
