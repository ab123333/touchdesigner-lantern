"""Probe the actual ray construction in a separate float TOP. Never issue game inputs."""
import hashlib
import json
import math
from pathlib import Path
import re
import traceback
import uuid

import numpy as np


def definitions(source):
    pattern = r'(?m)^(?:void|bool|float|vec[234]|mat[234])\s+(\w+)\s*\([^{}]*?\)\s*\{'
    found = {}
    for match in re.finditer(pattern, source):
        depth = 1
        for i in range(match.end(), len(source)):
            depth += int(source[i] == '{') - int(source[i] == '}')
            if depth == 0:
                found[match[1]] = source[match.start():i+1]
                break
    return found


def probe_shader(source):
    functions = definitions(source)
    assert 'cameraRays(' in functions['main'] and 'cameraRays' in functions
    needed = {'cameraRays'}
    while True:
        children = {k for name in needed for k in re.findall(r'\b(\w+)\s*\(', functions[name]) if k in functions}
        if children <= needed:
            break
        needed |= children
    helpers = '\n'.join(body for name, body in functions.items() if name in needed)
    constants = '\n'.join(re.findall(r'(?m)^const\s+[^\n;]+;', source))
    return constants + '\nvec4 uBook,uCast,uAction,uStage,uBlade;\n' + helpers + r'''
    out vec4 fragColor;
    void main(){
        int tick=int(gl_FragCoord.x);
        int row=int(gl_FragCoord.y);
        int group=row/9;
        int cell=row%9;
        vec2 uv=vec2(float(cell%3)*.5,float(cell/3)*.5);
        float turn=0.,settle=1.,actorX=-6.8,actorY=0.,objX=-3.1;
        int page=0,dest=0;
        if(group<3){
            page=group;
            dest=min(2,group+1);
            if(tick<=128){
                turn=float(tick)/128.;
                actorX=6.75;objX=6.75;
            }else{
                page=dest;
                settle=float(tick-129)/64.;
                objX=page==1?0.:2.3;
            }
        }else{
            page=(group-3)%3;dest=page;
            actorX=mix(-7.75,7.75,float(tick)/193.);
            actorY=group>=6?3.0:0.;
            objX=page==0?2.6:page==1?0.:2.3;
        }
        uCast=vec4(actorX,actorY,settle,objX);
        uBook=vec4(float(page),float(dest),turn,12.);
        uAction=vec4(0.,0.,0.,0.);
        uStage=vec4(0.,0.,0.,0.);
        uBlade=vec4(0.);
        vec3 ori,dir;
        cameraRays(uv,ori,dir);
        vec3 plane=ori-dir*ori.z/dir.z;
        fragColor=TDOutputSwizzle(vec4(plane.xy,dir.xy/dir.z));
    }'''


def measure(data):
    assert data.shape==(81,194,4) and np.isfinite(data).all()
    d=data.reshape(9,9,194,4)
    width=d[:,5,:,0]-d[:,3,:,0]
    height=d[:,7,:,1]-d[:,1,:,1]
    assert (width>0).all() and (height>0).all(), 'Ray handedness'
    zoom=20./width
    pitch=-np.degrees(np.arctan(d[:,4,:,3]))
    # Stable reference includes turning chapter and the continuous camera arrival.
    for page in (0,1):
        assert width[page,64] >= 20
        assert width[page,64] >= 1.8*width[page,193]
        assert pitch[page,64] >= pitch[page,193]+5
        assert np.max(np.abs(d[page,:,128]-d[page,:,129])) < .012, 'Turn to new-spread camera cut'
        assert np.min(np.diff(width[page,:65])) >= -.025, 'Unsteady departure zoom'
        assert np.max(np.diff(width[page,129:])) <= .025, 'Unsteady arrival zoom'
        near_growth=height[page,129]/height[page,193]
        assert near_growth > 1.35, 'Actor fails to grow on landing'
        # Bound view/width/height motion per sample and test smooth ends at both joins.
        position=d[page,4,:,:2]
        assert np.linalg.norm(np.diff(position,axis=0),axis=1).max() < .30
        assert abs(width[page,1]-width[page,0]) < .075
        assert abs(width[page,193]-width[page,192]) < .075
    # Sample 194 knight x positions throughout each chapter and at a typical jump apex.
    actor_x=np.linspace(-7.75,7.75,194)
    lowest=1e3;highest=-1e3
    min_floor_x=1e3;max_floor_x=-1e3
    for group in range(3,9):
        y=3.0 if group>=6 else 0.0
        ux=(actor_x-d[group,3,:,0])/width[group]
        feet=(y-d[group,1,:,1])/height[group]
        head=(y+1.55-d[group,1,:,1])/height[group]
        assert ux.min()>.025 and ux.max()<.975, ('Knight left/right clipped',float(ux.min()),float(ux.max()))
        assert feet.min()>.04 and head.max()<.995, ('Knight top/bottom clipped',float(feet.min()),float(head.max()))
        # Ground-level resting cameras must keep the front and sides of the book outside the frame.
        # During a jump at maximum height the camera may reveal less ground, never more.
        floor_rays=d[group,0:3]
        z=-floor_rays[...,1]/floor_rays[...,3]
        x=floor_rays[...,0]+floor_rays[...,2]*z
        lowest=min(lowest,float(z.min()));highest=max(highest,float(z.max()))
        min_floor_x=min(min_floor_x,float(x.min()));max_floor_x=max(max_floor_x,float(x.max()))
        assert z.min()>-3.57+.12 and z.max()<6.85-.12
        assert x.min()>-9.18+.10 and x.max()<9.18-.10
    return dict(status='passed',camera_reference='Installed cameraRays executed on synthetic focus and transition coordinates',
                native_game_inputs='not modified',samples=int(d.shape[0]*d.shape[1]*d.shape[2]),
                settled_width=float(width[0,193]),midturn_width=float(width[0,64]),
                landing_start_width=float(width[0,129]),hero_height_ratio_midturn_to_settled=float(height[0,64]/height[0,193]),
                settled_pitch_degrees=float(pitch[0,193]),midturn_pitch_degrees=float(pitch[0,64]),
                settled_ground_extents=dict(min_x=min_floor_x,max_x=max_floor_x,min_z=lowest,max_z=highest),
                max_wrap_ray_delta=float(np.max(np.abs(d[0:2,:,128]-d[0:2,:,129]))))


def run_native():
    g=op('/project1/knight_game')
    display=g.op('book_spread')
    source=display.par.pixeldat.eval().text
    assert 'cameraRays' in source and 'book_guardian_actor' not in str(display.par.tops.val)
    assert g.op('book_guardian_actor') is None and g.op('boss_rig') is None
    assert 'boss_rig' not in g.op('book_actors').par.geometry.val
    backend=(Path(project.folder)/'touchdesigner/storybook/book.frag').read_text(encoding='utf-8-sig')
    assert backend.strip()==source.replace('\r\n','\n').strip(), 'Installed renderer differs from source'
    temp=g.create(baseCOMP,'camera_proof_'+uuid.uuid4().hex[:8])
    try:
        gpu=temp.create(glslTOP,'rays')
        gpu.par.pixeldat.eval().text=probe_shader(source)
        gpu.par.outputresolution='custom';gpu.par.resmult=False
        gpu.par.resolutionw,gpu.par.resolutionh=194,81
        gpu.par.format='rgba32float'
        gpu.cook(force=True)
        assert 'ERROR' not in gpu.compileResult, gpu.compileResult
        report=measure(gpu.numpyArray(delayed=False))
        state=g.op('game_state')
        tracked=bool(state['camera_tracking'][0])
        pose=bool(state['pose_active'][0])
        if not tracked:
            assert not pose, 'Absent performer activated a gesture'
        report['guardian_render_removed']=True
        report['observed_live_input']=dict(valid_pose=tracked,pose_active=pose,
            connected_pad=bool(state['connected'][0]),camera_settle=float(state['camera_settle'][0]))
        report['render_source_sha256']=hashlib.sha256(backend.encode()).hexdigest()
        return report
    finally:
        temp.destroy()


try:
    native_folder = project.folder
except NameError:
    native_folder = None
if native_folder is not None:
    try:
        report=run_native()
    except Exception:
        report=dict(status='failed',error=traceback.format_exc())
    out=Path(project.folder)/'.runtime/book_camera.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out,report['status'])
