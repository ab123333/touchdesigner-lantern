"""The campaign owns this transition. Engine time stays at the grid until the dissolve is over."""
import ctypes
import math
import time
import os
import json
import tempfile
from pathlib import Path

DURATION = 24.5
REENTRY_SECONDS = 10 * 60


class Reentry:
    """Sliding quiet period measured from the last exit, also across TD restarts."""
    def __init__(self, folder, wall=time.time):
        self.file = Path(folder)/'.runtime'/'ct5_crossing.json'
        self.wall = wall
        self.last = 0.
        try:
            obj = json.loads(self.file.read_text(encoding='utf-8'))
            if obj.get('cut') == 1:
                self.last = float(obj['last'])
        except (AttributeError, OSError, ValueError, TypeError, KeyError):
            pass

    def recent(self):
        return self.last > 0. and 0. <= self.wall() - self.last < REENTRY_SECONDS

    def remember(self):
        self.last = self.wall()
        tmp = None
        try:
            self.file.parent.mkdir(exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w', delete=False, dir=self.file.parent, encoding='utf8') as f:
                tmp = Path(f.name)
                json.dump(dict(cut=1, last=self.last), f)
            os.replace(tmp, self.file)
        except OSError:
            # A read-only installation can still remember reentry during this session.
            if tmp is not None:
                try: tmp.unlink(missing_ok=True)
                except OSError: pass


class Passage:
    def __init__(self, race, folder):
        self.race = race
        self.game = race.game
        self.cache = Reentry(folder)
        self.screen = self.game.op('ct5_crossing')
        self.movie = self.game.op('ct5_film')
        self.playing = False
        self.sound = None
        self.eligible = False
        self.elapsed = 0.
        self.starts = 0
        self.reason = 'idle'
        self.reader = None
        self.start = None

    def begin(self, exe):
        self.eligible = False
        self.host = self.race.router.host
        self.remembered = False
        self.elapsed = 0.
        self.start = None
        self.reason = 'direct'
        if self.cache.recent():
            self.reason = 'recent'
            self.eligible = True
            return
        folder = exe.parents[3]/'Orbit'
        movie = folder/'Crossing.mp4'
        if not movie.is_file():
            self.reason = 'missing'
            return
        self.wav = folder/'Crossing.wav'
        self.host.hold = True
        self.playing = True
        self.entered = time.monotonic()
        self.armed = False
        self.cancel_at = None
        self.skip_at = None
        self.grid = None
        self.base = self.race.campaign.island
        self.old_pose = (self.base.cx,self.base.cy,self.base.zoom,self.base.clock)
        self.reader = None
        self.movie.par.file = str(movie)
        self.movie.par.index = 0
        self.movie.cook(force=True)
        self.screen.par.vec0valuex = 0.
        self.screen.par.vec0valuey = 0.
        self.reason = 'opening'
        for par, previous in self.race.suspended:
            if par.name=='active' and previous:
                self.reader=par
                self.reader.val=True
        self.race.route.par.index = 0

    def soundtrack(self):
        if not self.wav.is_file() or not self.base.fair.sound: return
        try:
            play=ctypes.WinDLL('winmm').PlaySoundW
            play.argtypes=[ctypes.c_wchar_p,ctypes.c_void_p,ctypes.c_uint]
            play.restype=ctypes.c_int
            if play(str(self.wav),None,0x20003):  # asynchronous WAV, no default chime
                self.sound=play
        except Exception:
            pass

    def end(self, reason):
        if not self.playing: return
        self.reason=reason
        if reason in ('decode','unavailable'): self.eligible=False
        self.playing=False
        self.host.hold=False
        self.race.route.par.index=1
        if self.sound:
            self.sound(None,None,0)
            self.sound=None
        if self.reader is not None:
            self.reader.val=False
            self.reader=None
        self.game.op('island_scene').par.vec5valuex=0
        self.movie.par.file=''

    def exit(self):
        if self.playing: self.end('return')
        if self.eligible and not getattr(self.host,'fail',''):
            self.cache.remember()
        self.eligible=False

    def input(self):
        # UE does not own the pad until the first visible countdown frame.
        b=self.race.campaign.buttons()
        api=self.game.op('ct5_host').module
        return (bool(b.get('accept')) or bool(api._key(32)&0x8000)), bool(b.get('menu'))

    def step(self):
        if not self.playing: return
        now=time.monotonic()
        if self.start is None:
            self.movie.cook(force=True)
            if self.movie.hasDecodeErrors or now-self.entered>4.:
                self.end('decode')
                return
            if not self.movie.isOpen or self.movie.isInvalid or self.movie.width<640: return
            self.start=now
            self.starts+=1
            self.race.route.par.index=2
            self.reason='playing'
            self.soundtrack()
        self.elapsed=now-self.start
        t=self.elapsed
        if self.movie.hasDecodeErrors or self.movie.isInvalid or self.screen.errors() or 'compile errors' in self.screen.warnings().lower():
            self.end('decode')
            return
        if not self.eligible and self.screen.width==1280 and self.movie.lastIndexUploaded>0:
            self.eligible=True
        if self.eligible and self.host.frame and not self.remembered:
            self.cache.remember()
            self.remembered=True
        skip,leave=self.input() if self.host.focus else (False,False)
        if leave:
            if self.cancel_at is None: self.cancel_at=now
            if now-self.cancel_at>=1.1:
                self.race.leave()
                return
        else:
            self.cancel_at=None
        if not skip: self.armed=True
        if skip and self.armed and self.skip_at is None:
            self.skip_at=now
            self.eligible=True
            if not self.host.frame:
                self.end('skipped')
                return
        if t < 2.7:
            # Move the actual live island camera. The save, pose and play clock stay untouched.
            u=min(1.,t/1.66)
            k=u*u*(3.-2.*u)
            cx,cy,z,clock=self.old_pose
            scene=self.game.op('island_scene')
            scene.par.vec5valuex=1.
            scene.par.vec1valuex=cx+(836.-cx)*k
            scene.par.vec1valuey=cy+(470.5-cy)*k
            scene.par.vec1valuez=z*(1.-k)
            scene.par.vec1valuew=clock+t
        self.movie.par.index=min(734,int(t*30.))
        self.screen.par.vec0valuex=t
        # Wait on the final parked frame when a machine has a cold shader cache.
        if self.host.frame:
            if self.grid is None:
                self.grid=now
            alpha=min((now-self.grid)/.38,(t-DURATION+.42)/.42)
            if self.skip_at is not None:alpha=(now-max(self.skip_at,self.grid))/.22
            alpha=max(0.,min(1.,alpha))
            self.screen.par.vec0valuey=alpha*alpha*(3.-2.*alpha)
            if alpha>=.999:
                self.end('skipped' if self.skip_at is not None else 'landed')
        elif t> DURATION+12.:self.end('waiting')
