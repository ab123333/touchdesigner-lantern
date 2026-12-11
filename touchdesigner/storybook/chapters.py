"""Execute DAT. One shared input layer and one window for the island and all stages."""
import time

CHAPTERS = (('book_callbacks','game_state'),('folk_callbacks','folk_state'),
            ('night_callbacks','night_state'))
MAP = 3


def uniform(node, slot, *values):
    for suffix,value in zip('xyzw', values):
        par = getattr(node.par,'vec%dvalue%s' % (slot,suffix))
        if abs(par.eval()-value) > .00001:
            par.val = value


class Campaign:
    def __init__(self, game):
        self.game = game
        self.models = [game.op(callback).module for callback,_ in CHAPTERS]
        self.states = [game.op(state) for _,state in CHAPTERS]
        self.display = game.op('chapter_turn')
        self.scene = game.op('island_scene')
        self.island = Island()
        self.current = MAP
        self.progress = 1.
        self.held = set()
        self.blocked = False
        self.last = time.monotonic()
        self.retry_at = self.last+12.
        for model in self.models:
            model.running = False
        for switch in ('current_page','previous_page'):
            game.op(switch).par.index = MAP
        uniform(self.display,0,1,1,MAP,MAP)
        self.draw_island()

    def draw_island(self):
        a = self.island
        uniform(self.scene,0,a.x,a.y,a.face,a.walk)
        uniform(self.scene,1,a.cx,a.cy,a.zoom,a.clock)
        uniform(self.scene,2,a.focus,a.stamps,a.clears,a.speed)
        uniform(self.scene,3,a.gauge,a.burst,a.mode,a.rotor)
        uniform(self.display,1,a.prompt(),a.clock,int(a.prompt() not in (9,10,23)),a.gauge)
        uniform(self.display,2,a.y,a.zoom,0,0)

    def buttons(self):
        g = self.game
        keys,pad = g.op('keyboard'),g.op('dualsense_raw')
        def value(node,name):
            channel = node[name]
            return float(channel[0]) if channel is not None else 0.
        def key(k):
            return bool(g.par.Keyboard) and value(keys,'k'+k)>.5
        connected = value(pad,'connected')>.5
        def padkey(k):
            return connected and value(pad,k)>.5
        def axis(k):
            v = value(pad,k) if connected else 0.
            return v if abs(v)>.19 else 0.
        x,y = axis('lx'),axis('ly')*(1 if bool(g.par.Invertattacky) else -1)
        return dict(menu=key('m') or padkey('b10'),
                    accept=key('z') or padkey(g.par.Jumpbutton.eval()),
                    use=key('e') or padkey(g.par.Attackbutton.eval()),
                    wide=key('v') or padkey('b4'),
                    dash=key('x') or padkey(g.par.Dashbutton.eval()) or padkey('b6'),
                    dx=(int(key('d'))-int(key('a'))) or x,
                    dy=(int(key('s'))-int(key('w'))) or y,
                    **{k:key(k) for k in '123'})

    def open_chapter(self,target,cleared=False):
        old = self.current
        if old==target:
            return
        if old!=MAP:
            self.models[old].running = False
        self.game.op('previous_page').par.index = old
        self.current = target
        if target==MAP:
            self.island.arrive(old,cleared)
            self.draw_island()
        else:
            model = self.models[target]
            model.running = False
            model.restart()
            self.states[target].cook(force=True)
        self.game.op('current_page').par.index = target
        self.progress = 0.
        uniform(self.display,0,0.,-1 if target==MAP else 1,target,old)
        self.blocked = True

    def cue(self):
        i = self.current
        m = self.models[i]._game
        if i==0:
            n = 26+m.lesson
            ready = (True,True,m.x>=-3.97 and m.face>0,-1.35<=m.x<=-.7 and m.face>0,
                     m.x>=.08 and m.face>0 and not m.blade_cd,abs(m.x-6.75)<.75,True)[m.lesson]
            if m.lesson==4 and m.blade_cd>0:
                n = 54
            elif m.lesson in (2,3,4) and not ready:
                n = 55
            elif m.lesson==5 and not ready:
                n = 56
            uniform(self.display,1,n,m.time,int(ready),m.lesson)
            focus = 3.03*math.tanh(.42*(m.x+.82))
            x = 640+120.75*((-6.12,-4.7,-2.59,0.,4.15,6.75,6.75)[m.lesson]-focus)
            y = (392,475,401,379,459,414,414)[m.lesson]
            uniform(self.display,2,x,y,m.objective_flash,0)
        elif i==1:
            k = m.phase
            ready = m.ready or k in (1,3,7,8,9)
            n = (33,34,35 if m.ready else 36,37,38,39,40,41,42,42)[k]
            if k in (5,6) and not m.ready:
                n = 43
            if k==4 and m.tray>427.5:
                n = 37
            x,y = ((184,609),(184,580),(530,m.tray-8),(530,m.tray-8),(835,403),
                   (1042,286),(1165,158),(1165,158),(1216,395),(1216,395))[k]
            uniform(self.display,1,n,m.clock,int(ready),m.grab)
            uniform(self.display,2,x,y,0,0)
        else:
            d=m.channels(0.)
            ready=d['cue']==1. or d['hint'] in (4,5,7)
            n=(44,45,46,47,48,49,50,51)[d['hint']]
            if d['cue']==2.:
                n=52
            elif not ready and m.phase==0:
                n=53
            x,y=((m.cart-76,488),(754,510),(859,515),(1088,470),(1112,492),(1112,492))[m.phase]
            if d['hint']==7:
                x=646
            uniform(self.display,1,n,m.clock,int(ready),0)
            uniform(self.display,2,x,y+40,0,0)

    def update(self,buttons,dt):
        down={k for k,v in buttons.items() if v and k not in ('dx','dy')}
        edges=down-self.held
        self.held=down
        if self.progress<1.:
            self.progress=min(1.,self.progress+dt/.88)
            self.display.par.vec0valuex=self.progress
            if self.progress>=1.:
                self.game.op('previous_page').par.index=self.current
                if self.current!=MAP:
                    self.cue()
            return
        if self.blocked:
            if down & {'accept','use','menu'}:
                return
            if self.current!=MAP:
                model=self.models[self.current]
                model._last_time=None
                model.running=True
            self.blocked=False
        for i,k in enumerate('123'):
            if k in edges and self.current!=i:
                self.open_chapter(i)
                return
        if self.current==MAP:
            target=self.island.update(buttons,edges,dt)
            self.draw_island()
            if target is not None:
                self.open_chapter(target)
            return
        if 'menu' in edges:
            self.open_chapter(MAP)
            return
        self.states[self.current].cook(force=True)
        model=self.models[self.current]
        if self.current==0:
            _tutorial_frame(absTime.frame)
        self.cue()
        if ((self.current==0 and model._game.finished) or
            (self.current==1 and model._game.phase==9) or
            (self.current==2 and model._game.phase==5)):
            self.open_chapter(MAP,True)

    def frame(self):
        now=time.monotonic()
        dt=max(0.,min(.08,now-self.last))
        self.last=now
        # A local Web Render navigation can be aborted while TD assigns a port.
        # Only retry initial connection, never interrupt a working camera.
        if self.retry_at and now>=self.retry_at:
            self.retry_at=None
            mp=op('/project1/MediaPipe')
            if mp and mp.fetch('hand_pose_arrived',None) is None:
                browser=mp.op('webBrowser1/webrender1')
                if browser:
                    browser.par.reload.pulse()
        if bool(self.game.par.Active):
            self.update(self.buttons(),dt)


_tutorial_start = onStart
_tutorial_frame = onFrameStart
_campaign = None


def onStart():
    global _campaign
    restore_assets(parent())
    _tutorial_start()
    _campaign = Campaign(parent())


def onFrameStart(frame):
    if _campaign is not None:
        _campaign.frame()
