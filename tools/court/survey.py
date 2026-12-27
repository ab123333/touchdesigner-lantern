"""Inspect the actual gameplay grid, not the design drawing."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'touchdesigner/storybook/sump'))
from marches import *
import highland as land

def sample(field,x,z):
    u=(x-COAST_ORIGIN[0])/COAST_STEP
    v=(z-COAST_ORIGIN[2])/COAST_STEP
    i=np.clip(np.floor(u).astype(int),0,len(field)-2)
    j=np.clip(np.floor(v).astype(int),0,len(field)-2)
    a,b=np.clip(u-i,0.,1.),np.clip(v-j,0.,1.)
    if field.ndim==3:a,b=a[...,None],b[...,None]
    c=np.maximum(a+b-1.,0.)
    return field[j,i]*(1.-a-b+c)+field[j,i+1]*(a-c)+field[j+1,i]*(b-c)+field[j+1,i+1]*c

def slope_test(f):
    for name,w,line in COAST_ROADS:
        v=np.concatenate([np.linspace(a,b,math.ceil(math.dist(a,b)/.13),endpoint=False) for a,b in zip(line,line[1:])])
        x,guide,z=v.T
        y=sample(f,x,z)
        dx=np.diff(x);dz=np.diff(z)
        slope=np.abs(np.diff(y)/np.hypot(dx,dz))
        i=np.argmax(slope)
        print('%12s %5.1f ~ %5.1f   worst %5.2f at %4.0f %4.0f  diff %5.2f m'%(name,y.min(),y.max(),slope[i],x[i],z[i],np.max(np.abs(y-guide))))
    for p in (-21.,-14.,-7.,0.,17.,33.,59.,88.,96.,101.,105.,125.,156.,201.):
        print('%3d'%p,' '.join('%3d'%round(t) for t in sample(f,np.arange(-130.,131.,10.),p)))

def plot(src,output):
    from PIL import Image,ImageDraw
    h=src['height'].astype(float)
    road=src['road'].astype(float)
    z,x=np.mgrid[0:len(h),0:len(h)]
    x=x*2.-576.;z=z*2.-896.
    if hasattr(land,'install_coast'):
        land.install_coast(h)
        idx=(abs(x)<80.)&(z> -24.)&(z<228.)
        h[idx]=[land.heath_height(float(u),float(v)) for u,v in zip(x[idx],z[idx])]
    dx,dy=np.gradient(h/2.)
    light=(.87+.4*dy+.33*dx)/np.sqrt(1.+dx*dx+dy*dy)
    landcolor=np.stack([np.interp(h,[10,20,55,85,142],s) for s in
        ((168,195,129,184,235),(141,178,155,166,231),(76,134,85,114,234))],2)
    mix=landcolor*light[:,:,None]
    shade=np.clip((h-3.)/13.,0.,1.)[:,:,None]
    mix=np.where((h<15.)[:,:,None],np.array([24,48,61])+np.array([38,68,62])*shade,mix)
    mix=np.where((road<.4)[:,:,None],np.array([210.,164.,92.]),mix)
    im=Image.fromarray(np.clip(mix[::-1],0,255).astype('uint8')).resize((866,866))
    d=ImageDraw.Draw(im)
    for label,(a,y,b),*rest in HEARTH_PADS:
        x=(a+576.)*.75;z=(256.-b)*.75
        d.ellipse((x-4,z-4,x+4,z+4),fill='#ffd680',outline='#000000')
        d.text((x+6,z-7),label,fill='white',stroke_width=1,stroke_fill='#1c2628')
    im.save(output)

if __name__=='__main__':
    dest=Path(sys.argv[1])
    from terraces import grade
    src=grade(dest)
    slope_test(src['height'])
    plot(src,dest/'terrain.png')
