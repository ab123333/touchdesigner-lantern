"""Build one shared rest mesh and separate pose/render buffers for page turns."""

def bookbinder_stage(game, actors):
    import td

    def ensure(owner, kind, name, x, y):
        item=owner.op(name)
        if item is None:
            item=owner.create(kind,name)
            item.nodeX,item.nodeY=x,y
        return item

    camera=ensure(game,td.cameraCOMP,'paper_camera',250,1920)
    camera.par.projection='ortho'
    camera.par.orthowidth=480
    camera.par.tz=300
    camera.par.ty=134
    camera.par.far=1000
    palettes=[]
    for i,actor in enumerate(actors):
        label=actor.name[4:]
        x=450+i*200
        skin=ensure(game,td.scriptTOP,'bones_'+label,x,2400)
        skin.par.callbacks=game.op('palette_callbacks')
        skin.par.format='rgba32float'
        mat=ensure(game,td.glslMAT,'ink_'+label,x,2240)
        mat.par.vdat=game.op('coat_vertex')
        mat.par.pdat=game.op('coat_pixel')
        mat.par.sampler0name='uPalette'
        mat.par.sampler0top=skin
        geo=ensure(game,td.geometryCOMP,'actor_'+label,x,2080)
        if geo.op('torus1'):
            geo.op('torus1').destroy()
        if i==0:
            body=ensure(geo,td.scriptSOP,'bookbinder',0,0)
            body.par.callbacks=game.op('mesh_callbacks')
        else:
            body=ensure(geo,td.selectSOP,'bookbinder',0,0)
            body.par.sops=game.op('actor_school/bookbinder')
        body.render=body.display=True
        geo.par.material=mat
        out=ensure(game,td.renderTOP,'figure_'+label,x,1920)
        out.par.geometry=geo
        out.par.camera=camera
        out.par.resolutionw=800
        out.par.resolutionh=600
        out.par.resmult='off'
        actor.par.tops=out.path
        palettes.append(skin)
    return palettes
