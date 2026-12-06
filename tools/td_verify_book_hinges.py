"""Run synchronously inside TD. Instrument the installed renderer's geometric basis."""
from pathlib import Path
import hashlib
import json
import math
import re
import traceback
import uuid

import numpy as np


def definition(source, name):
    match = re.search(r'\b(?:void|vec3)\s+' + name + r'\s*\([^{}]*\)\s*\{', source)
    if not match:
        raise ValueError('Missing shipped function: ' + name)
    depth = 1
    for i in range(match.end(), len(source)):
        depth += int(source[i] == '{') - int(source[i] == '}')
        if not depth:
            return source[match.start():i+1]
    raise ValueError('Unterminated GLSL function: ' + name)


def diagnostic(source):
    leaf = definition(source, 'leaf')
    up = definition(source, 'cardUp')
    model = definition(source, 'modelLeaf')
    cut = definition(source, 'cutout')
    house = definition(source, 'foldedHouse')
    pi = re.search(r'const float PI\s*=\s*[^;]+;', source).group()
    # Keep the exact geometry construction and layout calls. Substitute numerical
    # measurements only after positions/axes have been computed, before rasterization.
    prefix = cut[:cut.index('vec4 bounds=')]
    assert 'cardUp(' in prefix and 'leaf(rootL,ang)' in prefix and 'cardUp(' in house
    assert re.search(r'hitRect\(root,A,V,local,d\)', cut)
    assert 'foldedHouse(' in model and 'houseFace(2,' in house and 'houseFace(3,' in house
    prefix += '''
        if (target != tile) return;
        vec3 unitHeight=V/height;
        vec3 host=vec3(-sin(ang),cos(ang),0.);
        vec3 localAnchor=vec3(x,elevation+layer,z);
        vec3 expected=vec3(localAnchor.x*cos(ang)-localAnchor.y*sin(ang),
                           localAnchor.x*sin(ang)+localAnchor.y*cos(ang),localAnchor.z);
        // Rest offsets are texture padding or a jumping actor's offset above the hinge.
        vec3 measured=root+A*.5-unitHeight*restY;
        observe(dot(unitHeight,host),distance(measured,expected),
                max(abs(length(unitHeight)-1.),abs(dot(normalize(A),unitHeight))));
    }
    '''
    house = house.replace('vec3 front=foot-', '''
        hFoot=foot; hScale=scale; hNormal=vec3(-sin(angle),cos(angle),0.);
        vec3 rawFoot=vec3(x,lift+.036,z);
        vec3 expected=vec3(rawFoot.x*cos(angle)-rawFoot.y*sin(angle),
                           rawFoot.x*sin(angle)+rawFoot.y*cos(angle),rawFoot.z);
        hPivotError=distance(foot,expected);
        vec3 front=foot-''')
    assert 'hPivotError=distance' in house
    # The full modelLeaf is intentionally unedited. A new class of geometry needs its
    # own observation rather than silently falling back to a fabricated representative.
    assert set(re.findall(r'\b(\w+)\s*\(', re.sub(r'//[^\n]*', '', model))) <= {
        'for','modelLeaf','cutout','foldedHouse','if','max','min','clamp','abs','mix','float'}
    return pi + '''
    out vec4 fragColor;
    vec4 uCast,uBlade,uBook,uPieces;
    int target,rowNo;
    vec3 hFoot,hNormal,roofJoin;
    float hScale,hPivotError;
    vec4 reading;
    void observe(float dotH, float rootError, float formError){
        if(reading.a<0.)reading=vec4(dotH,rootError,formError,float(rowNo+1));
        else reading=vec4(min(dotH,reading.x),max(rootError,reading.y),max(formError,reading.z),reading.a);
    }
    ''' + leaf + '\n' + up + '\n' + prefix + '''
    void houseFace(int kind,int chapter,vec3 p,vec3 a,vec3 b){
        if(kind<2 && target==16){
            observe(dot(normalize(b),hNormal),hPivotError,
                    abs(dot(p-hFoot,hNormal)));
        }
        if(kind==2){roofJoin=p+a;return;}
        if(kind==3 && target==17){
            // Pitch is intentional. The shared ridge rises 1.18 * scale above the floor.
            observe(dot(p-hFoot,hNormal)/(1.18*hScale),hPivotError,distance(p,roofJoin));
        }
    }
    ''' + house + '\n' + model + '''
    void main(){
        int col=int(gl_FragCoord.x);
        rowNo=int(gl_FragCoord.y);
        // 34 feature IDs (-16..17), three opening fractions per ID.
        target=col/3-16;
        float opening=float(col%3)*.5;
        int chapter=rowNo%3;
        uBook=vec4(float(chapter),float((chapter+1)%3),opening,0.);
        float side=((rowNo/3)%2)==0?-1.:1.;
        float angles[4]=float[4](0.,.55,1.48,2.73);
        float angle=side*angles[rowNo/6];
        uCast=vec4(side*3.11,1.2,0.,0.);
        uPieces=vec4(-4.8,0.,1.65,.7);
        uBlade=vec4(side*2.42,1.76,1.,0.);
        reading=vec4(-1.);
        modelLeaf(chapter,side,angle,opening,true,.072);
        fragColor=TDOutputSwizzle(reading);
    }
    '''


def assess(data):
    assert data.shape == (24,102,4) and np.isfinite(data).all(), data.shape
    summary = {}
    max_error = 4e-5
    for target in range(-16,18):
        area = data[:,(target+16)*3:(target+17)*3,:]
        mask = area[:,:,3] > .5
        if not np.any(mask):
            continue
        assert np.array_equal(mask[:,0],mask[:,1]) and np.array_equal(mask[:,1],mask[:,2]), target
        rows = np.flatnonzero(mask[:,0])
        present = area[rows]
        normal_dot = present[:,:,0]
        want = np.array([0.,math.sqrt(.5),1.],dtype=np.float32)
        delta = float(np.abs(normal_dot-want).max())
        anchor = float(present[:,:,1].max())
        form = float(present[:,:,2].max())
        assert max(delta,anchor,form) < max_error, (target,delta,anchor,form)
        summary[str(target)] = dict(configurations=len(rows), leaf_normal_dot=np.round(normal_dot.mean(axis=0),7).tolist(),
            max_normal_error=delta, max_hinge_anchor_error=anchor, max_basis_or_seam_error=form,
            source_rows=sorted(int(row)-1 for row in present[:,0,3]))
    expected = set(range(0,12)) | {15,16,17,-1,-2,-3,-4,-5,-6,-7,-8,-10,-12,-13,-14,-15,-16}
    measured = set(map(int,summary))
    assert measured == expected, ('Missing or unexpected model features', expected ^ measured)
    # Width and height on both left/right moving leaves, with the knight airborne.
    for target in (-10,-12,16,17):
        rows = summary[str(target)]['source_rows']
        assert {int(row/3)%2 for row in rows} == {0,1} and {row//6 for row in rows} == {0,1,2,3}
    return summary


def run_hinge_check():
    g = op('/project1/knight_game')
    rendered = g.op('book_spread')
    dat = rendered.par.pixeldat.eval()
    if not hasattr(dat,'text'):
        dat=g.op(str(dat))
    native_source=dat.text
    file_hash=hashlib.sha256(native_source.replace('\r\n','\n').encode('utf-8')).hexdigest()
    repo_source=(Path(project.folder)/'touchdesigner/storybook/book.frag').read_text(encoding='utf-8-sig')
    assert native_source.replace('\r\n','\n').strip()==repo_source.strip(), 'Native GLSL differs from the working copy'
    source = diagnostic(native_source)
    token=uuid.uuid4().hex[:10]
    nodes=[]
    try:
        pix = g.create(textDAT, 'probe_hinge_code_'+token); nodes.append(pix)
        pix.text=source
        target=g.create(glslTOP, 'probe_hinge_'+token); nodes.append(target)
        target.par.pixeldat=pix.path
        target.par.outputresolution='custom'
        target.par.resolutionw,target.par.resolutionh=102,24
        if hasattr(target.par,'resmult'):
            target.par.resmult=False
        par = target.par.format
        formats=list(zip(par.menuNames,par.menuLabels))
        chosen=next((name for name,label in formats
              if name.lower() in ('rgba32float','rgba32f','rgba32floatcolor') or
              ('32' in label and 'float' in label.lower() and 'rgba' in label.lower())),None)
        assert chosen is not None, formats
        par.val=chosen
        target.cook(force=True)
        assert not target.errors(), target.errors()
        values=target.numpyArray(delayed=False)
        summary=assess(values)
        return dict(status='passed', source=dat.path, shader_sha256=file_hash, pixel_format=chosen,
            geometry='GPU execution of installed modelLeaf calls, leaf/cardUp, cutout basis, house walls and shared ridge',
            angles_radians=[0,.55,1.48,2.73], leaf_sides=[-1,1], chapters=[0,1,2],
            opening=[0,.5,1], features=summary,
            controls='Only visible-gating and dynamic actor positions are synthetic. Every sampled placement uses shipped modelLeaf.',
            feature_types={'-10':'knight','-12':'moon blade','-1/-2':'lanterns',
              '-3':'bridge','-4':'bells','-5':'door','-7':'cast marker',
              '0..11,15':'decorative cutouts','16':'folded house walls','17':'pitched roof ridge'},
            roof='The two sloped facets share their ridge. Normalized ridge elevation is tested; the facets stay pitched.')
    finally:
        for node in reversed(nodes):
            node.destroy()


destination=Path(project.folder)/'.runtime/book_hinges.json'
try:
    report=run_hinge_check()
except BaseException:
    report=dict(status='failed',error=traceback.format_exc())
destination.parent.mkdir(exist_ok=True)
tmp=destination.with_suffix('.tmp')
tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
tmp.replace(destination)
print(destination, report['status'])
