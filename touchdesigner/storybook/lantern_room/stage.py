"""Painted backdrop and projected shadow play behind the depth-tested paper figures."""
class LanternRoom:
    def __init__(self,game):
        import td
        self.game=game
        def get(owner,kind,name,x,y):
            obj=owner.op(name)
            if obj is None:
                obj=owner.create(kind,name)
                obj.nodeX,obj.nodeY=x,y
            return obj
        # Catch taps shorter than one render frame, local to the PLAY panel.
        self.shortcuts=get(game,td.keyboardinDAT,'chapter_shortcuts',1790,1900)
        self.shortcuts.par.panels=game.op('PLAY')
        self.shortcuts.par.callbacks=game.op('chapter_keys')
        self.shortcuts.store('pending',set())
        self.shortcuts.store('pressed',set())
        camera=get(game,td.cameraCOMP,'lantern_camera',1470,1900)
        camera.par.projection='ortho'
        camera.par.orthowidth=12.8
        camera.par.tz=16.
        camera.par.ty=2.8
        camera.par.far=60.
        buffer=get(game,td.scriptTOP,'lantern_joints',1490,2370)
        buffer.par.callbacks=game.op('palette_callbacks')
        buffer.par.format='rgba32float'
        self.palette=buffer
        dat=game.op('lantern_assembly')
        self.rig=dat.module
        tex=get(game,td.moviefileinTOP,'lantern_surfaces',1290,2370)
        tex.par.file='assets/storybook/lantern_materials.png'
        self.paper=game.op('lantern_paper')
        self.paper.par.tops=tex.path
        self.angle=0.
        self.zoom=1.
        self.pitch=.15
        self.center=(640.,360.,0.)
        self.inspect=False
        items=[]
        for i,tag in enumerate(('set','player','keeper')):
            mat=get(game,td.glslMAT,'lantern_'+tag+'_mat',1300+200*i,2210)
            mat.par.vdat=game.op('lantern_'+tag+'_vert')
            mat.par.pdat=game.op('keeper_paint' if tag=='keeper' else 'lantern_finish')
            mat.par.cullface='neither'
            samplers=[('Rig',buffer)]
            if tag=='keeper':
                samplers.append(('Portrait',game.op('folk_room')))
            else:
                samplers.extend([('Surface',tex),('Bones',game.op('bones_attic'))])
            for j,(key,top) in enumerate(samplers):
                getattr(mat.par,'sampler%dname'%j).val='u'+key
                getattr(mat.par,'sampler%dtop'%j).val=top.path
            geo=get(game,td.geometryCOMP,'lantern_'+tag,1300+200*i,2060)
            if geo.op('torus1'):geo.op('torus1').destroy()
            if tag=='keeper':
                mesh=get(geo,td.scriptSOP,'paper_layers',0,0)
                mesh.par.callbacks=game.op('keeper_patterns')
            elif tag=='set':
                mesh=get(geo,td.scriptSOP,'carved_parts',0,0)
                mesh.par.callbacks=dat
            else:
                mesh=get(geo,td.selectSOP,'bookbinder',0,0)
                mesh.par.sops=game.op('actor_school/bookbinder')
            mesh.render=mesh.display=True
            geo.par.material=mat
            items.append(geo.path)
        out=get(game,td.renderTOP,'lantern_render',1300,1900)
        out.par.geometry=' '.join(items)
        out.par.camera=camera
        out.par.resolutionw=1280
        out.par.resolutionh=720
        out.par.resmult='off'
        out.par.antialias='aa4'
        out.par.format='rgba16float'
        self.output=out
        game.op('folk_scene').par.tops=game.op('cat_attic').path+' '+out.path

    def reset_camera(self):
        self.angle,self.pitch,self.zoom=0.,.15,1.
        self.center=(640.,360.,0.)
        self.inspect=False

    def update(self,hero,model3d):
        frames=self.rig.room_pose(hero,scenery=False)
        table=np.zeros((37,3,4),dtype='f')
        table[:len(frames)]=frames
        table[31,0,:3]=frames[9]@np.array([302.,300.,-28.,1.])
        table[31,0,3]=hero.clock
        table[31,1]=hero.x,hero.y,hero.face,hero.phase
        table[31,2]=hero.lamp_x,hero.lamp_y,hero.grab,int(hero.ready)
        table[32,0]=self.angle,self.pitch,self.zoom,int(model3d)
        table[32,1]=(*self.center,1.)
        table[32,2]=hero.planks.flash,hero.planks.recent,hero.drawer,hero.tray
        self.palette.store('palette',table)
        self.palette.cook(force=True)
        uniform(self.paper,0,hero.x,hero.y,hero.face,hero.step_cycle)
        uniform(self.paper,1,hero.phase,hero.drawer,hero.tray,int(hero.ready))
        uniform(self.paper,2,hero.lamp_x,hero.lamp_y,hero.grab,hero.fold)
        uniform(self.paper,3,hero.clock,self.angle,self.zoom,int(self.inspect))
        uniform(self.paper,4,*self.center,self.pitch)
        self.output.cook(force=True)
