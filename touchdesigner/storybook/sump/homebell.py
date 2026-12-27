"""Five keepsakes for the homecoming bell. First three bits mirror the old album."""
import json
import time
from pathlib import Path


class Homebell:
    STOPS = (0, 1, 2, 12, 13)

    def __init__(self, folder, clears=0):
        self.path = Path(folder) / '.runtime/return-light.json'
        self.mask = clears & 7
        try:
            doc = json.loads(self.path.read_text(encoding='utf8'))
            if isinstance(doc,dict) and doc.get('version') == 1:
                if doc.get('wheel') is True:self.mask |= 8
                if doc.get('bell') is True:self.mask |= 16
        except (OSError,ValueError):
            pass
        self.retry = self.dirty = 0
        self.reset_race()
        self.chapter = None
        self.rearm = 0.
        self.arrived = self.reward_at = 0.
        self.reward = -1
        # On a completed save the boat is already tied to the pier.
        self.docked = self.mask == 31
        self.sailing = None

    def save(self, now, force=False):
        if not self.dirty or (not force and now < self.retry):return
        tmp = self.path.with_suffix('.tmp')
        try:
            self.path.parent.mkdir(exist_ok=True,parents=True)
            tmp.write_text(json.dumps(dict(version=1,wheel=bool(self.mask&8),
                                           bell=bool(self.mask&16))),encoding='utf8')
            tmp.replace(self.path)
            self.dirty = 0
        except OSError:
            self.retry = now+2.

    def reset_race(self):
        self.course = self.previous_gate = self.previous_lap = None
        self.gates = 0
        self.duel = None

    def drive(self, status):
        # Observe *changes* only. The initial gate may be numbered 0 or 1.
        # A countdown, a route switch and a reset to grid are never victories.
        if status.get('phase') != 2 or status.get('paused') or not status.get('received'):
            return False
        track,lap,gate,count = (status.get(k) for k in ('course','lap','gate','gates'))
        if not all(type(n) is int for n in (track,lap,gate,count)) or not 0 <= gate <= count or count < 1:
            return False
        duel=bool(status.get('duel'))
        if duel:
            # The host counts physical crossings once. A normal timing gate
            # on the straight is not a pursuit arc, even on the same track.
            self.duel=True
            self.gates=0
            self.course,self.previous_lap,self.previous_gate=track,lap,gate
            arcs,passes=status.get('arcs'),status.get('passes')
            return (type(arcs) is int and type(passes) is int and status.get('time',0)>0.
                    and arcs>=1 and (arcs>=2 or passes>=1 or bool(self.mask&4)))
        if (self.duel or self.course != track or lap < self.previous_lap or
            (lap == self.previous_lap and gate < self.previous_gate)):
            self.gates = 0
        elif (status.get('time',0) > 0 and abs(status.get('speed',0)) > 1. and
              (gate == self.previous_gate+1 or
               (lap == self.previous_lap+1 and self.previous_gate >= count-1))):
            self.gates += 1
        self.duel=False
        self.course,self.previous_lap,self.previous_gate = track,lap,gate
        return self.gates >= (1 if self.mask & 4 else 2)

    def collect(self, clears, now, *, won=False, race=None):
        before = self.mask
        self.mask |= clears & 7
        if won:self.mask |= 16
        if race is not None:
            if not self.mask & 8 and self.drive(race):self.mask |= 8
        elif self.course is not None:
            self.reset_race()
        added = self.mask ^ before
        if added & 24:self.dirty = 1
        if added:
            self.reward = 5 if self.mask == 31 else added.bit_length()-1
            self.reward_at = now
        self.save(now)
        return added

    @property
    def next_stop(self):
        return next((i for i in range(5) if not self.mask & (1 << i)), 5)

    def tick(self, c, now):
        racing = c.race.running
        scene = 4 if c.in_sump else 3 if racing else -1 if c.current == MAP else c.current
        if scene != self.chapter:
            if scene == -1 and self.chapter in (3,4):
                # The landing is a portal. Discard the end of a gesture from
                # the previous scene before accepting another open-then-pinch.
                self.rearm = now+1.
                c.island.fair.hand(None)
            self.chapter,self.arrived = scene,now
        if racing:
            stats = c.race.router.status()
        else:
            stats = None
        self.collect(c.island.clears,now,won=c.in_sump and c.level.won,race=stats)
        c.island.return_light = self.mask
        if scene == 4:
            c.level.relics = self.mask
            return
        if scene == 0:
            uniform(c.display,9,self.mask,-1,0.,0.)
            return
        clock = now-self.arrived
        # Ribbons are contextual, never cover a puzzle prompt or the journal.
        row, opacity, signal = -1,1.,(0.,0.,0.,0.)
        linger = self.reward >= 0 and now-self.reward_at < 6.
        if scene < 0:
            # Wait for the player to come back, including when the last light
            # was earned halfway through a drive or before leaving the bell.
            if self.mask == 31 and not self.docked and c.progress >= 1.:
                self.docked = True
                self.sailing = now
                c.island.overview = c.island.first_walk = True
                c.island.reward(19)
                c.chime('win')
            arrival = 1. if self.sailing is None else min(1.,(now-self.sailing)/4.)
            uniform(c.scene,6,self.mask,self.next_stop,arrival,0.)
            if c.island.fair.mode == 0 and c.progress >= 1.:
                if linger:row = 5+self.reward
                elif self.mask == 31:row = 10
                elif not self.mask and clock<4.2 and c.island.focus==0:row = 16
                elif c.island.focus in self.STOPS:
                    i=self.STOPS.index(c.island.focus)
                    row = i if not self.mask & (1<<i) else self.next_stop
                elif clock < 7.:row = self.next_stop
                if self.dirty:row = 17
        elif scene == 1:
            bridge = c.models[1]._game.planks
            bridge.bell = bool(self.mask & 1)
            if not c.room.inspect and c.progress >= 1.:
                if bridge.active and bridge.bell:
                    index = bridge.held if bridge.held >= 0 else bridge.hover
                    if index >= 0:
                        signal = (*bridge.slots[index],1.,float(bridge.aligned))
                    row = 11
                elif clock < 6.:row = 11 if bridge.bell else 1
        elif scene == 2:
            h=c.models[2]._game
            h.wick = bool(self.mask & 2)
            if c.progress >= 1.:
                if h.won:row = 10 if self.mask == 31 else 7
                elif h.gripped and h.wick:
                    signal = (h.lift,h.TARGET,2.,float(h.near))
                    row = 12
                elif clock < 6.:row = 12 if h.wick else 2
        elif scene == 3:
            # Don't cover the live video during hand-off or pause.
            if stats.get('phase') == 2 and not stats.get('paused'):
                if not self.mask & 8:
                    if stats.get('duel'):
                        row=20 if self.mask&4 else 19 if stats.get('arcs') else 21 if stats.get('passes') else 18
                        if 0.<stats.get('time',0)<3.:row=22
                    else:row=13 if self.mask & 4 else 14+min(self.gates,1)
                elif linger:row = 5+self.reward
            target = c.game.op('route_race')
            uniform(target,0,self.mask,row,now%128,opacity)
            return
        uniform(c.display,9,self.mask,row,now%128,opacity)
        uniform(c.display,10,*signal)
