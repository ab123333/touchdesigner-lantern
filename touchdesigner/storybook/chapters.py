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
        self.save = TravelSave(Path(project.folder,'.runtime','album.json'), self.island)
        self.hand = self.models[0].CameraHand()
        self.audio = Chimes(Path(project.folder,'.runtime'))
        self.handle_offset = self.gate_rise = self.rope_wind = 0.
        self.touch = TouchEvents()
        self.connected = False
        self.last_rumble = None
        self.animators = [BinderyMotion() for _ in range(4)]
        self.actors = [game.op('cat_'+name) for name in ('school','attic','parade','island')]
        self.model3d = True
        self.palettes = bookbinder_stage(game,self.actors)
        self.room = LanternRoom(game)
        self.animate(MAP,0.)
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

    def animate(self,scene,dt):
        model=self.island if scene==MAP else self.models[scene]._game
        if scene==2:
            gap=model.cart-model.x
            goal=max(0.,112.-gap)*ease01((gap-30.)/27.) if model.phase==0 and model.cart<504. else 0.
            if dt==0. or model.x<=78.:
                self.handle_offset=0.
            self.handle_offset+=(goal-self.handle_offset)*(1.-math.exp(-dt*14.))
            self.gate_rise=min(1.,self.gate_rise+dt/.45) if model.phase>=4 else 0.
            self.rope_wind=min(1.,self.rope_wind+dt/.35) if model.phase>=3 else 0.
            uniform(self.game.op('night_scene'),8,self.handle_offset,self.gate_rise,self.rope_wind,0)
        elif scene==0:
            uniform(self.game.op('book_spread'),6,int(model.planks.complete),
                    int(model.planks.active),min(1.,model.door_age/.47),model.planks.flash)
        elif scene==1:
            uniform(self.game.op('folk_scene'),5,model.planks.mask,int(model.planks.active),
                    int(self.room.inspect),int(self.model3d))
        data=self.animators[scene].sample(scene,model,dt)
        if self.model3d or (scene==1 and self.room.inspect):
            palette=self.palettes[scene]
            palette.store('palette',pose(data))
            palette.cook(force=True)
            self.game.op("figure_"+self.actors[scene].name[4:]).cook(force=True)
        uniform(self.actors[scene],7,int(self.model3d or (scene==1 and self.room.inspect)))
        for index,values in enumerate(data):
            uniform(self.actors[scene],index,*values)
        if scene==1:
            self.room.update(model,self.model3d or self.room.inspect)

    def draw_island(self):
        a = self.island
        uniform(self.scene,0,a.x,a.y,a.face,a.walk)
        uniform(self.scene,1,a.cx,a.cy,a.zoom,a.clock)
        uniform(self.scene,2,a.focus,a.stamps,a.clears,a.speed)
        uniform(self.scene,3,a.gauge,a.burst,a.mode,a.rotor)
        uniform(self.display,1,a.prompt(),a.clock,int(a.prompt() not in (9,10,23)),a.gauge)
        f = a.fair
        self.save.sync(a)
        uniform(self.scene,4,f.seals,f.dusk,f.trail,int(f.mode>0))
        tx,ty = STOPS[f.trail] if f.trail>=0 else (-1.,-1.)
        uniform(self.display,2,a.y,a.zoom,(tx-a.cx)*1280./(1672.-530.*a.zoom),
                (ty-a.cy)*1280./(1672.-530.*a.zoom))
        for slot,values in enumerate(f.channels(),3):
            uniform(self.display,slot,*values)
        uniform(self.display,7,a.clears,a.stamps,int(f.night),int(f.sound))
        uniform(self.display,8,f.trail,f.dusk,int(self.save.failed),a.focus)

    def buttons(self):
        g = self.game
        keys,pad = g.op('keyboard'),g.op('dualsense_raw')
        taps = self.room.shortcuts.fetch('pending')
        self.room.shortcuts.store('pending',set())
        def value(node,name):
            channel = node[name]
            return float(channel[0]) if channel is not None else 0.
        def key(k):
            return bool(g.par.Keyboard) and (k in taps or value(keys,'k'+k)>.5)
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
                    journal=key('q') or padkey('b5'), reset=key('r'), orbit=key('o'),
                    mute=key('n'), style=key('b'), wide=key('v') or padkey('b4'),
                    dash=key('x') or padkey(g.par.Dashbutton.eval()) or padkey('b6'),
                    dx=(int(key('d'))-int(key('a'))) or x,
                    dy=(int(key('s'))-int(key('w'))) or y,
                    **{k:key(k) for k in '123'})

    def open_chapter(self,target,cleared=False):
        old = self.current
        self.island.fair.open(Fair.WALK)
        if old==target:
            return
        _feedback.stop()
        self.touch = TouchEvents()
        if cleared:
            self.vibrate('clear')
            self.chime('win')
        if old!=MAP:
            self.models[old].running = False
        if target==1 or old==1:
            self.room.reset_camera()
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
        self.touch.sample(target,self.island if target==MAP else self.models[target]._game)
        self.animators[target].reset()
        self.animate(target,0.)
        self.game.op('current_page').par.index = target
        self.progress = 0.
        uniform(self.display,0,0.,-1 if target==MAP else 1,target,old)
        self.blocked = True

    def cue(self):
        i = self.current
        m = self.models[i]._game
        if i in (0,1) and m.planks.active:
            b=m.planks
            uniform(self.display,1,b.prompt(),b.age,int(b.aligned or b.hover>=0),5)
            for slot,values in enumerate(b.uniforms(),3):
                uniform(self.display,slot,*values)
            return
        uniform(self.display,3,0.,0.,0.,0.)
        if i==0:
            c = self.models[0]._channels
            if c.get('fingers',0.):
                uniform(self.display,3,0.,1.,c.get('pinch',0.),0.)
                uniform(self.display,8,1280*c['thumb_x'],720*c['thumb_y'],1280*c['index_x'],720*c['index_y'])
            n = (26,27,28,29,30,75,31,32)[m.lesson]
            ready = (True,True,m.x>=-3.97 and m.face>0,-1.35<=m.x<=-.7 and m.face>0,
                     m.x>=.08 and m.face>0 and not m.blade_cd,True,abs(m.x-6.75)<.75,True)[m.lesson]
            if m.lesson==4 and m.blade_cd>0:
                n = 54
            elif m.lesson in (2,3,4) and not ready:
                n = 55
            elif m.lesson==6 and not ready:
                n = 56
            uniform(self.display,1,n,m.time,int(ready),m.lesson)
            focus = 3.03*math.tanh(.42*(m.x+.82))
            x = 640+120.75*((-6.12,-4.7,-2.59,0.,4.15,4.55,6.75,6.75)[m.lesson]-focus)
            y = (392,475,505,435,463,591,414,414)[m.lesson]
            uniform(self.display,2,x,y,m.objective_flash,0)
        elif i==1:
            k = m.phase
            ready = m.ready or k in (1,3,7,8,9)
            n = (33,34,35 if m.ready else 36,37,38,39,40,41,42,42)[k]
            if k in (5,6) and not m.ready:
                n = 43
            if k==2 and m.planks.complete and not m.ready:
                n=76
            if k==4 and m.tray>427.5:
                n = 37
            x,y = ((184,609),(184,580),(685,m.tray-8),(685,m.tray-8),(835,403),
                   (1042,286),(1165,158),(1165,158),(1216,325),(1216,325))[k]
            if k==2 and not m.planks.complete:
                x,y=350.,455.
            if k==3 or (k==2 and m.ready):
                x,y=762.,m.tray-20.
            if k==4 and m.ready:
                x,y=894.,397.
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
            x,y=((m.cart-79,517),(754,510),(859,515),(1088,470),(1112,492),(1112,492))[m.phase]
            if d['hint']==7:
                x=646
            uniform(self.display,1,n,m.clock,int(ready),0)
            uniform(self.display,2,x,y+40,0,0)

    def chime(self, effect):
        if not effect:
            return
        if self.island.fair.sound:
            self.audio.play(effect)

    def vibrate(self, name):
        if name and self.connected and _feedback.play(name):
            self.last_rumble = name

    def update(self,buttons,dt,hand=None):
        down={k for k,v in buttons.items() if v and k not in ('dx','dy')}
        edges=down-self.held
        self.held=down
        if self.save.failed and self.current!=MAP:
            self.save.sync(self.island)
        if self.progress<1.:
            self.progress=min(1.,self.progress+dt/.88)
            self.display.par.vec0valuex=self.progress
            if self.progress>=1.:
                self.game.op('previous_page').par.index=self.current
                if self.current!=MAP:
                    self.cue()
            return
        if 'mute' in edges:
            self.island.fair.sound = not self.island.fair.sound
            self.save.sync(self.island)
            self.chime('note1')
        if 'style' in edges:
            self.model3d=not self.model3d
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
            was=self.island.stamps
            target=self.island.update(buttons,edges,dt,hand)
            self.chime('win' if was!=self.island.stamps else self.island.fair.signal)
            self.vibrate(self.touch.sample(MAP,self.island))
            self.animate(MAP,dt)
            self.draw_island()
            if target is not None:
                self.open_chapter(target)
            return
        if 'menu' in edges:
            self.open_chapter(MAP)
            return
        model=self.models[self.current]
        hero=model._game
        if self.current==1:
            if 'orbit' in edges:
                if self.room.inspect:
                    self.room.reset_camera()
                    model.running=True
                    model._last_time=None
                else:
                    self.room.inspect=True
                    model.running=False
                    self.room.angle=.28
                    self.room.zoom=1.04
                    _feedback.stop()
                    hero.planks._cancel()
            if self.room.inspect:
                # Stay within the paper theatre's sight lines (30 degrees either way).
                self.room.angle=max(-.524,min(.524,self.room.angle+buttons.get('dx',0.)*dt*.8))
                self.room.zoom=max(.8,min(1.9,self.room.zoom-buttons.get('dy',0.)*dt*.64))
                self.animate(1,0.)
                uniform(self.display,1,-2.,0.,0.,0.)
                return
        before=(hero.lesson if self.current==0 else hero.phase, getattr(hero,'latch',0))
        if self.current in (0,1):
            hero.planks.update(dt,buttons,edges,hand)
            if hero.planks.event:
                self.chime({'grab':'tick','align':'note1','fit':'turn','bridge':'win',
                            'reject':'miss'}[hero.planks.event])
        self.states[self.current].cook(force=True)
        after=(hero.lesson if self.current==0 else hero.phase, getattr(hero,'latch',0))
        self.vibrate(self.touch.sample(self.current,hero))
        if 'reset' in edges:
            _feedback.stop()
        if after>before and not (self.current==0 and after[0]==6):
            self.chime('note'+str(after[0]%3))
        self.animate(self.current,dt)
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
        connected = self.game.op('dualsense_raw')['connected'][0]>.5 and bool(self.game.par.Active)
        if not connected and self.connected:
            _feedback.stop()
        self.connected = connected
        if bool(self.game.par.Active):
            sample = None
            if self.current == MAP and (self.island.fair.mode in (1,2,3) or
                    (self.island.fair.mode == 0 and self.island.focus >= 3)):
                sample = self.hand.read(op('/project1/MediaPipe'), now)
            if self.current in (0,1) and self.models[self.current]._game.planks.active:
                sample = self.hand.read(op('/project1/MediaPipe'),now)
            self.update(self.buttons(),dt,sample)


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
