"""Preview edition of the campaign. The existing first two chapters stay intact."""
class DragonTheatre:
    def __init__(self,g):
        import td
        def ensure(owner,kind,name,x,y):
            obj=owner.op(name)
            if obj is None:
                obj=owner.create(kind,name)
                obj.nodeX,obj.nodeY=x,y
            return obj
        dat=g.op('dragon_mesh')
        self.rig=dat.module
        self.camera_reset()
        palette=ensure(g,td.scriptTOP,'dragon_joints',2330,2360)
        palette.par.callbacks=g.op('palette_callbacks')
        palette.par.format='rgba32float'
        self.palette=palette
        mat=ensure(g,td.glslMAT,'dragon_ink',2330,2200)
        mat.par.vdat=g.op('dragon_vert')
        mat.par.pdat=g.op('dragon_frag')
        mat.par.cullface='neither'
        for i,(key,top) in enumerate([('Rig',palette),('Bones',g.op('bones_parade')),
                  ('Ink',g.op('lantern_surfaces')),('Scales',g.op('dragon_scales')),
                  ('Source',g.op('dragon_source'))]):
            getattr(mat.par,'sampler%dname'%i).val='u'+key
            getattr(mat.par,'sampler%dtop'%i).val=top.path
        items=[]
        for j,tag in enumerate(('stage','cat')):
            geo=ensure(g,td.geometryCOMP,'dragon_'+tag,2330+210*j,2040)
            if geo.op('torus1'):geo.op('torus1').destroy()
            if j==0:
                mesh=ensure(geo,td.scriptSOP,'theatre',0,0)
                mesh.par.callbacks=dat
            else:
                mesh=ensure(geo,td.selectSOP,'bookbinder',0,0)
                mesh.par.sops=g.op('actor_school/bookbinder')
            mesh.render=mesh.display=True
            geo.par.material=mat
            items.append(geo)
        # Each draw uses a different vertex entry point but identical camera and paper.
        cat=ensure(g,td.glslMAT,'dragon_fur',2540,2200)
        cat.par.vdat=g.op('dragon_cat_vert')
        cat.par.pdat=mat.par.pdat.eval()
        cat.par.cullface='neither'
        for i in range(5):
            for suffix in ('name','top'):
                p='sampler%d%s'%(i,suffix)
                getattr(cat.par,p).val=getattr(mat.par,p).val
        items[1].par.material=cat
        out=ensure(g,td.renderTOP,'dragon_render',2340,1870)
        out.par.geometry=' '.join(obj.path for obj in items)
        out.par.camera=g.op('lantern_camera')
        out.par.resolutionw=1280
        out.par.resolutionh=720
        out.par.resmult='off'
        out.par.antialias='aa4'
        out.par.format='rgba16float'
        self.output=out
        g.op('night_scene').par.tops=out.path+' '+palette.path

    def camera_reset(self):
        self.zoom=1.
        self.angle=0.
        self.center=(792.5,496.,0.)
        self.inspect=self.hidden=False

    def render(self,h):
        data=self.rig.dragon_pose(h)
        data[32,0]=self.angle,.13,self.zoom,int(self.inspect or self.hidden)
        data[32,1]=(*self.center,0.)
        data[32,2]=h.speed,int(h.hand_grip),int(h.won),h.win_age
        self.palette.store('palette',data)
        self.palette.cook(force=True)
        self.output.cook(force=True)


class DragonCampaign(Campaign):
    def __init__(self,game):
        super().__init__(game)
        self.dragon=DragonTheatre(game)
        self.wind=DragonSound(game)
        self.start_page()
        self.last=time.monotonic()

    def start_page(self):
        self.open_chapter(2)
        self.progress=1.
        self.display.par.vec0valuex=1.
        self.game.op('previous_page').par.index=2
        self.blocked=False
        self.cue()

    def cue(self):
        if self.current!=2:
            return super().cue()
        uniform(self.display,1,-2.,0.,0.,0.)

    def open_chapter(self,target,cleared=False):
        if self.current==2 or target==2:
            self.wind.stop()
            self.dragon.camera_reset()
        super().open_chapter(target,cleared)

    def animate(self,scene,dt):
        if scene!=2:
            return super().animate(scene,dt)
        h=self.models[2]._game
        # The standing pose comes from the same skeleton as chapter two.
        from types import SimpleNamespace
        sample=SimpleNamespace(clock=h.clock,x=h.x,y=h.y,vy=0.,face=h.face,
                               support=True,phase=2,ready=False,hold=0.)
        data=list(self.animators[2].sample(1,sample,dt))
        b=h.blast
        tuck=math.sin(math.pi*min(1.,max(0.,b/.55)))
        data[2]=(.83 if h.phase<5 else .24,.48*tuck,0.,tuck*.88)
        if h.gripped:
            a=4.78*h.lift
            data[3]=(43.+12.*math.sin(a),-82.+14.*math.cos(a),1.,0.)
        if h.won:
            hop=math.sin(math.pi*min(1.,h.win_age/.47))
            data[5]=(1.,1.,29.*hop,0.)
            data[3]=(52.,-105.+9.*math.sin(12.*h.win_age),.81,0.)
        if b>=0.:
            data[6]=(data[6][0],0.,max(data[6][2],tuck*1.6),data[6][3])
        self.palettes[2].store('palette',pose(data))
        self.palettes[2].cook(force=True)
        self.dragon.render(h)

    def update(self,buttons,dt,hand=None):
        if self.current!=2 or self.progress<1.:
            return super().update(buttons,dt,hand)
        down={k for k,v in buttons.items() if v and k not in ('dx','dy')}
        keys=down-self.held
        self.held=down
        if self.blocked:
            if down & {'accept','use','menu'}:return
            self.blocked=False
        model=self.models[2]
        d=self.dragon
        h=model._game
        if 'menu' in keys:
            self.open_chapter(MAP,h.won)
            return
        for i,k in enumerate(('1','2')):
            if k in keys:
                self.open_chapter(i)
                return
        if 'mute' in keys:
            self.island.fair.sound=not self.island.fair.sound
            self.save.sync(self.island)
            self.wind.stop()
        if 'reset' in keys or (h.won and keys & {'3','use','accept'}):
            self.wind.stop()
            _feedback.stop()
            model.restart()
            self.animators[2].reset()
            h=model._game
            d.camera_reset()
        if 'wide' in keys:d.hidden=not d.hidden
        if 'orbit' in keys:
            if d.inspect:d.camera_reset()
            else:
                d.inspect=True
                d.angle=.17
                _feedback.stop()
        if d.inspect:
            d.angle=max(-.37,min(.37,d.angle+buttons.get('dx',0.)*dt*.62))
            d.zoom=max(.89,min(1.64,d.zoom-buttons.get('dy',0.)*dt*.57))
            d.render(h)
            return
        if hand is None and h.phase<2 and bool(self.game.par.Active):
            hand=self.hand.read(op('/project1/MediaPipe'),time.monotonic())
        step=int(h.step_cycle/math.pi)
        h.advance(dt,buttons,hand)
        for name in h.events:
            if self.island.fair.sound:self.wind.play(name)
            self.vibrate(DRAGON_RUMBLE[name])
        if self.island.fair.sound and h.phase==5 and int(h.step_cycle/math.pi)!=step:
            self.wind.play('step')
        self.states[2].cook(force=True)
        self.animate(2,dt)
        self.cue()

_base_exit=onExit
def onExit():
    if _campaign is not None and hasattr(_campaign,'wind'):
        _campaign.wind.close()
    _base_exit()
