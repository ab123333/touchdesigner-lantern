"""Bind the optional test site to the campaign's input and presentation."""
class SumpRenderer:
    def __init__(self,g):
        import td
        def ensure(owner,kind,name,x,y):
            item=owner.op(name)
            if item is None:
                item=owner.create(kind,name)
                item.nodeX,item.nodeY=x,y
            return item
        mesh=g.op('sump_mesh')
        self.runtime=mesh.module
        self.rig=ensure(g,td.scriptTOP,'sump_rig',3370,2350)
        self.rig.par.callbacks=g.op('palette_callbacks')
        self.rig.par.format='rgba32float'
        self.skin=g.op('bones_parade')
        geos=[]
        for j,name in enumerate(('hall','traveller')):
            mat=ensure(g,td.glslMAT,'sump_mat_'+name,3130+220*j,2170)
            mat.par.vdat=g.op('sump_cat_vert' if j else 'sump_vert')
            mat.par.pdat=g.op('sump_frag')
            mat.par.cullface='neither'
            mat.par.sampler0name='uRig'
            mat.par.sampler0top=self.rig
            mat.par.sampler1name='uBones'
            mat.par.sampler1top=self.skin
            geo=ensure(g,td.geometryCOMP,'sump_'+name,3130+220*j,2010)
            if geo.op('torus1'):geo.op('torus1').destroy()
            if j:
                shape=ensure(geo,td.selectSOP,'cat',0,0)
                shape.par.sops=g.op('actor_school/bookbinder')
            else:
                shape=ensure(geo,td.scriptSOP,'layout',0,0)
                shape.par.callbacks=mesh
            shape.render=shape.display=True
            geo.par.material=mat
            geos.append(geo.path)
        self.render=ensure(g,td.renderTOP,'sump_depth',3130,1830)
        self.render.par.camera=g.op('lantern_camera')
        self.render.par.geometry=' '.join(geos)
        self.render.par.resolutionw=1280
        self.render.par.resolutionh=720
        self.render.par.antialias='aa4'
        self.render.par.format='rgba16float'
        self.render.par.resmult='off'
        g.op('sump_scene').par.tops=self.render.path+' '+self.rig.path

    def draw(self,s):
        climb=s.motion and s.motion[0]=='climb'
        stride=s.clock*9. if climb else s.travel*4.
        run=.8 if climb else min(1.,s.speed/4.5)
        air=float(not s.grounded and not s.motion)
        action=.86 if climb else .25 if s.prompt else 0.
        tuck=math.sin(math.pi*s.phase01) if s.action=='dodge' else 0.
        drive=math.sin(math.pi*s.phase01) if s.action in ('heavy','light') else 0.
        points=pose(((s.clock,stride,run,1.),(air,max(0.,s.vy/6.2),0.,run*.065+drive*.14),
                     (.12,tuck*.8,0.,0.),(36.,-117. if climb else -71.,action,0.),
                     (-1.,0.,0.,0.),(1.,float(s.won),0.,s.flash),(1.,tuck,run,0.)))
        data=self.runtime.transforms(s,points)
        self.rig.store('palette',data)
        self.rig.cook(force=True)
        self.skin.store('palette',points)
        self.skin.cook(force=True)
        self.render.cook(force=True)


class SumpCampaign(UnifiedCampaign):
    def __init__(self,game):
        super().__init__(game)
        self.site=SumpRenderer(game)
        self.mouse=SumpMouse(game)
        self.snap=SnapDetector()
        self.level=None
        self.enter_sump()
        self.last=time.monotonic()
        self.score=IslandMusic()
        self.music=game.op('sump_bgm')
        self.music_out=game.op('sump_bgm_out')
        self.music_mix=game.op('sump_bgm_mix')
        self.music_info=game.op('sump_bgm_info')
        self.music_time=self.last
        self.music_menu=MusicMenu(project.folder,self.music.par.volume.eval())
        self.music.par.volume=self.music_menu.volume
        game.op('music_switch').par.index=0
        self.music.par.reloadpulse.pulse()
        self.update_music()
        self.music.par.play=True
        self.music.par.cuepulse.pulse()
        self.music_out.par.active=True

    def update_music(self):
        now=time.monotonic()
        distance=None
        race=getattr(self,'race',None)
        if self.current==MAP and not self.in_sump and not (race and race.running):
            x,y=STOPS[13]
            distance=math.hypot(self.island.x-x,self.island.y-y)
        sample=self.music_info['true_sample']
        length=self.music_info['true_file_length']
        gain=self.score.advance(sample[0] if sample is not None else -1,
                                length[0] if length is not None else 0,
                                distance,now-self.music_time)
        self.music_time=now
        if abs(self.music_mix.par.gain.eval()-gain)>1e-7:
            self.music_mix.par.gain=gain

    def enter_sump(self):
        self.mouse.release()
        self.snap.reset()
        self.in_sump=True
        if self.level is None or self.level.won:
            self.level=self.site.runtime.NightSump()
        self.level.held={'use','accept','menu'}
        self.level.map_open=False
        self.level.mouse_active=False
        self.hand_armed=False
        self.held=set()
        self.site.draw(self.level)
        self.game.op('ct5_switch').par.index=3

    def stop_music(self):
        self.music_out.par.active=False
        self.music.par.play=False
        self.music_menu.save()

    def leave_sump(self):
        self.mouse.release()
        self.snap.reset()
        self.in_sump=False
        _feedback.stop()
        self.game.op('ct5_switch').par.index=0
        self.island.fair.hand(None)
        self.island.x,self.island.y=STOPS[13]
        self.island.focus=13
        self.island.follow(1.)
        self.blocked=True
        self.held=set()
        self.animate(MAP,0.)
        self.draw_island()

    def frame(self):
        if self.in_sump and not self.game.par.Active:
            self.mouse.release()
            self.snap.reset()
        try:
            super().frame()
        except Exception:
            self.mouse.release()
            raise

    def buttons(self):
        b=super().buttons()
        if not self.in_sump:return b
        keys=self.game.op('keyboard')
        pad=self.game.op('dualsense_raw')
        def key(k):
            v=keys['k'+k]
            return int(bool(self.game.par.Keyboard) and v is not None and v[0]>.5)
        def stick(k):
            v=pad[k]
            if not self.connected or v is None:return 0.
            return v[0] if abs(v[0])>.2 else 0.
        b['turn']=key('l')-key('j') or stick('zaxis')
        b['pitch']=key('k')-key('i') or stick('zrot')
        b['restart']=key('t')
        b['accept']=b['accept'] or key('space')
        def button(i):
            c=pad['b'+str(i)]
            return self.connected and c is not None and c[0]>.5
        # The campaign's R1 normally duplicates sprint. Here it attacks.
        b['dash']=key('x')
        # Only the controller shares a button between rolling and sprinting.
        b['run_key']=button(3)
        b['attack']=key('u') or button(6)
        b['heavy']=key('y') or button(8)
        b['heal']=b['1'] or button(4)
        b['guard']=key('f') or button(5)
        b['journal']=key('q') or button(14)
        b['wide']=key('v')
        b['lock']=key('h') or button(12)
        b['cycle']=key('b') or button(11)
        b['dodge']=key('c') or button(7)
        b['torch']=key('g')
        enabled=bool(self.game.par.Keyboard) and not (self.level.map_open or
                 self.level.won or b['menu'] or b['journal'])
        was_captured=self.mouse.view is not None
        self.mouse.actions(b)
        b['look_x'],b['look_y']=self.mouse.sample(enabled)
        # Use held states for sprint, even before the first capture click.
        # Query keyboard modifiers only while this PLAY window has focus.
        if enabled and (self.mouse.view or (self.mouse.window and self.mouse.window.foreground())):
            b['dash']=b['dash'] or self.mouse.modifier(0x10) or bool(self.mouse.panel.panel.rselect.val)
            if self.mouse.view and b['attack'] and self.mouse.modifier(0x11):
                b['attack'],b['heavy']=False,True
        if was_captured and not self.mouse.view:
            b['attack']=b['heavy']=b['lock']=False
        return b

    def update(self,b,dt,hand=None):
        if not self.in_sump:
            return super().update(b,dt,hand)
        self.game.op('ct5_switch').par.index=3
        s=self.level
        if b.get('menu') or (s.won and b.get('use')):
            self.leave_sump()
            return
        if b.get('restart') and 'restart' not in s.held:
            self.snap.reset()
            s=self.level=self.site.runtime.NightSump()
            s.say(5,'turn')
        if b.get('mute') and 'mute' not in s.held:
            self.island.fair.sound=not self.island.fair.sound
            self.save.sync(self.island)
        now=time.monotonic()
        enabled=bool(self.game.par.Active) and not (s.map_open or s.won or b.get('journal') or not s.alive)
        if enabled and self.mouse.window and not self.mouse.window.foreground():enabled=False
        if enabled:
            mp=op('/project1/MediaPipe')
            if hand is None:hand=self.hand.read(mp,now)
            if self.snap.read(mp,now):b=dict(b,snap=True)
        else:
            self.snap.reset()
        s.gesture={'ready':1,'pinched':2,'cooldown':3}.get(self.snap.state,0)
        if enabled and s.gesture<2 and hand is not None and len(hand)==5:
            if hand[4]>.55:self.hand_armed=True
            if hand[4]<.35 and self.hand_armed:
                self.hand_armed=False
                if s.prompt:b=dict(b,use=True)
        else:self.hand_armed=False
        s.advance(dt,b)
        if s.won or s.map_open:self.mouse.release()
        s.mouse_active=self.mouse.view is not None
        combat_audio=any(k in ('light','heavy','hit','kill','dodge','lock','hurt','talk')
                         for k,_ in s.combat_events)
        for sound in s.events:
            self.chime(sound)
            if not combat_audio:
                self.vibrate(dict(turn='lock',win='clear',miss='miss',tick='land',
                                  note0='lift',note1='grab',note2='bridge').get(sound))
        for event,_ in s.combat_events:
            self.vibrate(dict(light='slash',heavy='throw',hit='break_seal',kill='clear',
                              dodge='dash',hurt='hard_land',death='miss',lock='align',
                              empty='reject',ignite='bell',talk='grab',block='pin',
                              parry='bell',heal='lift',bottle='fit').get(event))
            if event=='break':self.vibrate('hard_land')
            sound=dict(death='miss',ignite='turn',empty='tick').get(event)
            if sound:self.chime(sound)
        self.site.draw(s)


_unified_exit=onExit
def onExit():
    try:
        if _campaign is not None and hasattr(_campaign,'mouse'):
            _campaign.stop_music()
            _campaign.mouse.release()
    finally:
        _unified_exit()
