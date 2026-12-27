"""Build the coast's Gothic stonework in native Grape.

python scripts/grapy_dev.py run -- <path/to/grape_vigil.py> <output.npz>

All sections, stones, glass lights and plant forms are made here. No example
scenes or existing models are used. Each carved volume has a closed back.
"""
from pathlib import Path
import math
import sys
import numpy as np
import grape as g
sys.path.insert(0,str(Path(__file__).resolve().parent))
from grape_court import catalog,detail

PI=math.pi
# Radial section. The two mouldings cast separate shadows on the hollow
# between them. The rear roll is shallower and leads into a full soffit.
ROLL=np.array([(0.,-.093),(.018,-.121),(.043,-.129),(.061,-.102),
               (.084,-.091),(.107,-.118),(.122,-.161),(.157,-.162),
               (.181,-.133),(.181,.111),(.148,.137),(.109,.121),
               (.087,.093),(.061,.094),(.037,.121),(.013,.113),(.0,.091)])
SIMPLE=np.array([(.0,-.104),(.031,-.143),(.114,-.143),(.161,-.101),
                 (.161,.107),(.117,.137),(.034,.137),(.0,.094)])

class Stone:
    """Grape indexed solids. Preserve joint boundaries for mortar and shading."""
    def __init__(self):
        self.xyz=[]
        self.faces=[]
        self.islands=0

    def sweep(self,sections,loop=False,invert=False):
        b=len(self.xyz)
        rows=np.asarray(sections,dtype='d')
        length,n=rows.shape[:2]
        assert n>=3 and length>=2
        self.xyz.extend(rows.reshape(-1,3))
        faces=[]
        for i in range(length-1+int(loop)):
            a=b+i*n
            c=b+((i+1)%length)*n
            for j in range(n):
                v=(j+1)%n
                faces.append((a+j,a+v,c+v,c+j))
        if not loop:
            # Cap even deeply rebated sections through the concave ear clip.
            faces.append(tuple(reversed(range(b,b+n))))
            faces.append(tuple(range(b+n*(length-1),b+n*length)))
        self.faces.extend([f[::-1] for f in faces] if invert else faces)
        self.islands+=1

    def close(self,name,wear=0.):
        raw=g.Detail()
        raw.appendIndexedPolygons(np.asarray(self.xyz,dtype='d'),self.faces)
        detail(name,raw)
        p=catalog[name+'_p'];f=catalog[name+'_f']
        weather=np.asarray(g.sampleFbm3D(np.ascontiguousarray(p,dtype='d'),
                     seed=19831+len(name),scale=7.89,octaves=6),'f').reshape(-1)
        catalog[name+'_noise']=weather
        if wear:
            # FBM erodes actual arrises; no post-render bending or relief cards.
            for i in range(3):
                field=np.asarray(g.sampleFbm3D(np.ascontiguousarray(p,dtype='d'),
                           seed=4217+i*103,scale=16.17,octaves=4),'f').reshape(-1)
                p[:,i]+=field*wear*(.46+.741*np.abs(weather))
        # Mirrored sweeps reverse their winding up front. Keep the signed
        # volume of the complete set positive after the Grape conversion.
        a,b,c=p[f].astype('d').transpose(1,0,2)
        assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-10)
        pairs=np.vstack([f[:,(j,(j+1)%3)] for j in range(3)])
        _,counts=np.unique(np.sort(pairs,axis=1),axis=0,return_counts=True)
        assert np.all(counts==2),name
        assert len(np.unique(pairs,axis=0))==len(pairs),name
        volume=float(np.sum(a*np.cross(b,c))/6.)
        assert abs(volume)>1.e-7,(name,volume)
        if volume<0.:catalog[name+'_f']=f[:,::-1].copy()
        print('closed',name,self.islands,'volume',round(abs(volume),6),flush=True)


def lancet(name,rise,blocks,profile):
    # Two-centred arch. Each offset curve terminates at the same seam.
    # Canted outer stones stay wider on the extrados, even at the crown.
    radius=.5*(1.+rise*rise)
    out=Stone()
    for s in (-1.,1.):
        for i in range(blocks):
            test=np.linspace(i+.009,i+.991,3)/blocks
            if i==0:test[0]=.0
            rr=radius+profile[:,0]
            theta=test[:,None]*np.arccos((radius-1.)/rr)[None,:]
            split=.004*math.sin(i*12.741+s*.381)
            x=s*(rr*np.cos(theta)+1.-radius)
            y=rr*np.sin(theta)
            z=profile[:,1]+split+.0*x
            out.sweep(np.stack((x,y,z),2),invert=s<0.)
    out.close(name,.0058 if len(profile)>8 else .0024)


def quatrefoil():
    # Four arcs meet at small, pointed cusps. Sweep a stepped stone section
    # around the opening rather than filling it with a solid plate.
    part=Stone()
    rings=[]
    for j in range(4):
        for a in np.linspace(-PI*.25,PI*.25,16,endpoint=False):
            phi=a+j*PI*.5
            radius=.499*math.cos(a)+math.sqrt(.411**2-(.499*math.sin(a))**2)
            r=radius+SIMPLE[:,0]
            rings.append(np.stack((r*math.sin(phi),r*math.cos(phi),SIMPLE[:,1]),1))
    part.sweep(rings,loop=True)
    part.close('foiled',.0031)


def flyer():
    # A real half-arch buttress springs vertically from the outer pinnacle.
    # There is a full hollow below the raking cap and a moulded drip course.
    arm=Stone()
    for j in range(9):
        sections=[]
        for t in np.linspace(j+.014,j+.989,3)/9.:
            a=t*PI*.5
            x=1.-math.cos(a)
            y=.564*math.sin(a)
            v=np.array((-.564*math.cos(a),math.sin(a)))
            v/=np.linalg.norm(v)
            r=SIMPLE[:,0]*.563
            sections.append(np.stack((x+r*v[0],y+r*v[1],SIMPLE[:,1]*.373),1))
        arm.sweep(sections)
    arm.close('flyer',.0019)
    sill=Stone()
    rails=[]
    for t in (.0,1.):
        # The capping stone returns around the strut's sloping bed.
        rails.append([(t,.322+.427*t+h,z) for h,z in [
            (.0,-.052),(.012,-.069),(.028,-.067),(.031,-.052),(.042,-.052),
            (.063,.0),(.042,.052),(.031,.052),(.028,.067),(.012,.069),(.0,.052)]])
    sill.sweep(rails)
    sill.close('rake',.0011)


def crockets():
    sprig=Stone()
    for sign in (0.,1.,-1.):
        rings=[]
        for u in np.linspace(.0,1.,12):
            reach=1.-.41*abs(sign)
            height=.129*u+.231*math.sin(u*2.13)+.395*u**2
            span=(.032+.153*math.sin(PI*u)**.57)*reach
            x=sign*.251*u**1.27
            z=-(.59*u**1.45+.116*math.sin(5.29*u)-.217*u**5)*reach
            rings.append([(x+span*dx,height+span*dy,z+span*dz) for dx,dy,dz in [
              (-1.,.0,.0),(-.51,.04,-.264),(.0,.061,-.723),(.51,.04,-.264),(1.,.0,.0),
              (.76,-.06,.107),(.0,-.137,.419),(-.76,-.06,.107)]])
        sprig.sweep(rings)
    sprig.close('acanthus',.0056)


def lancet_glass():
    # Slightly crowned double pane. Taper finishes at a narrow lead cap.
    part=Stone()
    stations=[]
    for y,w in [(.0,.984),(.98,.992),(2.04,.993)]+[
            (2.04+2.*math.sin(a),2.*math.cos(a)-1.) for a in np.linspace(.17,1.039,10)]:
        stations.append([(x*w,y,z) for x,z in [(-1.,-.036),(-.814,-.048),(.0,-.071),(.814,-.048),
                  (1.,-.036),(1.,.044),(.0,.057),(-1.,.044)]])
    part.sweep(stations)
    part.close('blown',.003)


def spout():
    # A short, bent, grinning rain spout. The dark central section under the
    # snout is left open between the projecting upper jaw and the lower jaw.
    beast=Stone()
    angle=np.arange(10)*2.*PI/10.
    for profile in [
        [(0.,.0,.277,.346),(-.327,.107,.306,.387),(-.547,.181,.347,.413),
         (-.704,.168,.357,.39),(-.831,.116,.32,.301),(-.966,.073,.263,.184),
         (-1.17,-.066,.183,.113),(-1.247,-.073,.217,.143),(-1.336,-.096,.197,.109)],
        [(-.785,-.139,.272,.151),(-.921,-.198,.241,.114),
         (-1.132,-.319,.13,.074),(-1.294,-.332,.141,.047)]]:
        rings=[]
        for z,h,w,r in profile:rings.append(np.stack((w*np.sin(angle),h+np.cos(angle)*r,.0*angle+z),1))
        beast.sweep(rings)
    for s in (1.,-1.):
        rings=[]
        for x,y,z,w in [(.202,.296,-.57,.128),(.303,.497,-.475,.129),
                        (.36,.603,-.358,.061),(.392,.67,-.252,.007)]:
            rings.append(np.stack(((x+w*np.sin(angle))*s,.0*angle+y,z+w*np.cos(angle)),1))
        beast.sweep(rings,invert=s<0.)
    beast.close('spout',.021)


if __name__=='__main__':
    destination=Path(sys.argv[1])
    if destination.exists():raise FileExistsError(destination)
    lancet('ogive',1.746,8,ROLL)
    lancet('lancet',1.746,5,SIMPLE)
    lancet('spire_arch',2.28,7,ROLL)
    quatrefoil()
    flyer()
    crockets()
    lancet_glass()
    spout()
    np.savez_compressed(destination,**catalog)
    print('archive',destination.stat().st_size)
