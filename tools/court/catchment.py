"""Pack actual elevation, distance to road axes and Grape drainage into
one world-space lookup. Its centre samples are continuous at every tile seam.
"""
from survey import *
from pathlib import Path
import cv2
import sys

def build(folder,dest):
    size=2048
    from terraces import grade
    data=grade(folder)
    h=data['height']
    w=data['wet']
    x=(np.arange(size,dtype='f')+.5)*1152./size+COAST_ORIGIN[0]
    z=(np.arange(size,dtype='f')+.5)*1152./size+COAST_ORIGIN[2]
    p,q=np.meshgrid(x,z)
    out=np.zeros((size,size,3),dtype='f')
    out[:,:,2]=(sample(h,p,q)+5.)/151.
    out[:,:,0]=sample(w,p,q)
    dist=np.full_like(p,6.5)
    for name,width,line in COAST_ROADS:
        for (a,_,b),(c,_,d) in zip(line,line[1:]):
            box=np.s_[np.searchsorted(z,min(b,d)-7.):np.searchsorted(z,max(b,d)+7.),
                      np.searchsorted(x,min(a,c)-7.):np.searchsorted(x,max(a,c)+7.)]
            X=p[box]-a;Z=q[box]-b;dx=c-a;dz=d-b
            f=np.clip((X*dx+Z*dz)/max(.001,dx*dx+dz*dz),0.,1.)
            dist[box]=np.minimum(dist[box],np.hypot(X-dx*f,Z-dz*f))
    out[:,:,1]=dist/6.5
    assert np.isfinite(out).all()
    assert cv2.imwrite(str(dest/'T_Catchment_R.png'),np.round(np.clip(out,0.,1.)*255).astype('u1'))
    print('World lookup',out.shape,'area within 2 m of an axis',round(float(np.mean(dist<=2.)*1152.**2),1),'sqm')

if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
