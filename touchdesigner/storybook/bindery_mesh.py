"""Rest mesh. Point UV stores the two joint indices and second skin weight."""
from math import sin,cos,pi,sqrt

def onCook(s):
    s.clear()
    for attr in ('Cd','uv','N'):
        s.pointAttribs.create(attr)
    ginger='ffad38'
    white='fff0c8'
    red='e23421'
    gold='ffc443'
    ink='311c1b'
    bark='85381c'
    coat='14656b'
    hem='0f454c'
    def vertex(j,pos,norm,col):
        p=s.appendPoint()
        p.P=pos
        p.N=norm
        p.uv=(j,j,0.) if isinstance(j,int) else j
        p.Cd=tuple(int(col[i:i+2],16)/255. for i in (0,2,4))+(1.,)
        return p
    def join(a,b):
        for i in range(len(a)):
            f=s.appendPoly(4,closed=True,addPoints=False)
            for k,p in enumerate((a[i-1],b[i-1],b[i],a[i])):
                f[k].point=p
    def egg(j,c,r,col,tilt=0.,taper=0.,n=12):
        prev=None
        for k in range(n//2+1):
            a=pi*(2*k/n-.5)
            y=sin(a)
            row=[]
            for i in range(n):
                b=2*pi*i/n
                x,z=cos(b)*cos(a),sin(b)*cos(a)
                X,Y,Z=x*r[0]*(1-y*taper),y*r[1],z*r[2]*(1-y*taper)
                C,S=cos(tilt),sin(tilt)
                pos=(c[0]+X*C-Y*S,c[1]+X*S+Y*C,c[2]+Z)
                nx,ny,nz=x/r[0],(y+taper*(1-y*y))/r[1],z/r[2]
                row.append(vertex(j,pos,(nx*C-ny*S,nx*S+ny*C,nz),col))
            if prev:join(prev,row)
            prev=row
    def block(j,c,r,col):
        for k in range(3):
            for side in (-1,1):
                f=s.appendPoly(4,closed=True,addPoints=True)
                for i,(u,v) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
                    axes=[0,0,0]
                    axes[k],axes[(k+1)%3],axes[(k+2)%3]=side,u,v*side
                    pt=f[i].point
                    pt.P=tuple(a+b*d for a,b,d in zip(c,r,axes))
                    pt.N=tuple(side if t==k else 0. for t in range(3))
                    pt.uv=(j,j,0.)
                    pt.Cd=tuple(int(col[l:l+2],16)/255. for l in (0,2,4))+(1.,)
    # head, cream chin, ear shells and insets
    egg(2,(0,0,0),(50,41,42),ginger,taper=.13,n=32)
    egg(2,(0,-18,13),(42,23,32),white,n=24)
    for d in (-1,1):
        egg(2,(36*d,32,0),(16,28,12),bark,-.31*d,.63,16)
        egg(2,(36*d,32,2),(15,26,12),ginger,-.31*d,.67,16)
        egg(2,(36*d,34,8),(10,19,7),'ee7c59',-.31*d,.67)
        egg(2,(13*d,28,27),(3.6,10,5),bark,-.3*d,-.24)
        for h in (0,10):
            egg(2,(44*d,-5+h,16),(9,2.6,5),bark,.31*d)
        eye=3 if d<0 else 4
        egg(eye,(0,0,0),(10,15,6),ink,n=16)
        egg(eye,(0,-1,2),(8.7,12.5,5),'27191e',n=16)
        egg(eye,(-2,5,6),(3.4,4,2),'ffffff')
        egg(eye,(3,-6,6),(1.7,2,1),'ffa83d',n=8)
        egg(2,(18*d,18,33),(7,2,2),bark,.17*d)
        egg(2,(26*d,-13,33),(7,3.3,3),'f78b58')
        egg(2,(4*d,-19,45),(5,2,2),ink,.27*d)
        egg(2,(7*d,-13.7,42),(10,6,5),white)
        for k in range(2):
            egg(2,(40*d,-14-6*k,25),(17,1,1),ink,d*(.11-.24*k),n=8)
    egg(2,(0,28,30),(4,12,5),bark,taper=-.28)
    egg(2,(0,-11,47),(5,3.3,2.8),'642323',taper=-.32)
    # embroidered jacket and scarf
    egg(1,(0,20,0),(28,32,23),coat,taper=.13,n=20)
    egg(1,(0,3,0),(29,11,24),hem,n=20)
    egg(1,(0,7,0),(29,9,24),coat,n=20)
    block(1,(0,20,23),(1,18,.9),'e99b34')
    for h in (11,23,34):
        egg(1,(0,h,23),(8,1.4,1.4),hem,n=8)
        egg(1,(2,h,24),(2,2,2),gold,n=8)
    egg(1,(0,46,0),(35,12,31),'aa1c19',n=20)
    egg(1,(0,50,0),(35,10,31),red,n=20)
    egg(1,(-22,45,-18),(12,12,12),red)
    for j in (5,11):
        egg(j,(0,.5,0),(10,.73,10),'4d2922')
        egg(j+1,(0,.5,0),(9,.72,9),'6f3824')
        egg(j+2,(0,0,4),(12,11,17),'823c20')
        egg(j+2,(0,-6,4),(12,5,17),'391c19')
        egg(j+2,(0,6,0),(12,4,11),'ae5a2c')
        egg(j+2,(0,6,11),(3,2.5,1.5),gold,n=8)
        egg(j+3,(0,.5,0),(11,.77,11),coat)
        egg(j+4,(0,.43,0),(11,.78,11),coat,taper=-.13)
        egg(j+4,(0,.80,0),(12,.21,12),hem)
        egg(j+4,(0,.90,0),(12,.10,12),gold)
        egg(j+5,(0,0,0),(10,10,10),white)
        egg(j+5,(6,3,3),(5,6,5),white)
    # binding boards, page block, bookmark, brass corners
    block(17,(0,0,0),(14,20,5),white)
    for d in (-1,1):
        block(17,(0,0,d*6),(15,22,1.6),'8c3520')
        block(17,(0,0,d*7.5),(12,19,.4),'cf5725')
        block(17,(0,7,d*8),(6,7,.4),gold)
    block(17,(-13,0,0),(2,22,8),'672b1b')
    block(17,(6,-22,0),(2,7,1),red)
    # blade and lantern
    egg(18,(0,32,0),(7,37,2),'f6f5df',taper=.6,n=16)
    egg(18,(0,8,0),(14,3,4),gold)
    egg(19,(0,-20,0),(13,17,13),'ff962a',n=16)
    for h in (-6,-34):egg(19,(0,h,0),(10,3,10),'712c19')
    egg(19,(0,-20,8),(8,11,6),'ffe493')
    # Blended rings, shared by adjacent links. Each joint is at its rest station.
    for start,count,step in ((20,10,13),(31,5,17)):
        for i in range(count):
            prev=None
            col=(bark if i in (2,5,8,9) else ginger) if start==20 else red
            for t in ((0,.25,.5,.75,.9,1.) if i==count-1 else (0,.5,1.)):
                f=(i+t)/count
                rad=(7+6*f) if start==20 else 9-2*f
                if f>.90:rad*=.04+.96*sqrt(max(0.,1-((f-.90)*10)**2))
                row=[]
                for k in range(12):
                    a=k*pi/6
                    z=1 if start==20 else .32
                    row.append(vertex((start+i,start+i+1,t),(cos(a)*rad,(i+t)*step,sin(a)*rad*z),(cos(a),0,sin(a)/z),col))
                if prev:join(prev,row)
                prev=row
