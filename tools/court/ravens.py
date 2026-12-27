"""Seven ravens over the passes. Five independent rigid joints per animal."""
import math
import numpy as np
from geometry import UP,Z,X,TAU,ry,rz,rx,rgb,unit

def covey(m):
    m.zone=1
    black='201d22'
    def quill(p,along,cross,width,tone):
        u=np.linspace(0.,1.,8)[:,None]
        v=np.array([[-1.,-.15,0.,.13,1.]])
        w=(.091+np.sin(3.13*u)**.549)*(.994+.067*np.sin(u*29.+v*3.))
        shaft=(.231+.464*np.abs(v))*w-.733*u**3
        sheet=p+u[...,None]*along+(v*w*width)[...,None]*cross+shaft[...,None]*UP*width
        dye=rgb(tone)*(.857+.32*u-.19*np.abs(v)+.117*(v==0.))[...,None]
        m.sheet(sheet,dye.reshape(-1,3),(.171,.497),rough=.416,depth=.18)
    for j in range(7):
        m.chunk=2811+j
        joint=465+j*5
        m.at(joint=joint,mat=6)
        m.ball((.0,.0,.0),(.127,.138,.328),'26252a',15)
        m.path([(0.,.045,.155),(.0,.111,.298),(.0,.096,.381)],(.126,.111,.079),black,9)
        m.ball((0.,.117,.343),(.108,.111,.126),'232533',11)
        m.path([(.0,.112,.389),(.0,.133,.494),(.0,.09,.58),(.0,.061,.609)],
               (.071,.056,.021,.004),'201c1a',7,metal=.147)
        for side in (-1.,1.):
            m.ball((side*.087,.147,.384),(.019,.017,.018),'918251',7,metal=.763)
            m.path([(.066*side,-.05,-.054),(.083*side,-.119,-.146),
                    (.07*side,-.146,-.264)],(.038,.031,.009),'383738',6)
        for k in range(-5,6):
            a=.095*k
            quill(-Z*.213,ry(a)@(-Z)*(.444-.033*abs(k))+UP*.023,X,.057,'26262e')
        for i,s in enumerate((-1.,1.)):
            # The proximal wing is a shaped airfoil. Every distal feather is
            # bound to the wrist and fans over the adjacent one.
            m.at(joint=joint+1+i*2)
            m.path([(0.,0.,0.),(.253*s,.053,-.058),(.48*s,0.,.061)],(.091,.066,.052),black,8)
            for k in range(12):
                t=k/11.
                q=np.array((s*t*.436,.023*math.sin(t*3.14),t*t*.147-t*.098))
                quill(q,s*X*.119-Z*(.311+.116*math.sin(2.34*t)),X*s,.069,'292939')
            m.at(joint=joint+2+i*2)
            for k in range(11):
                t=k/10.
                q=s*X*t*.366
                v=s*X*(.169+.319*t)+Z*(-.541+.463*t+(.016 if k%2 else -.012))
                quill(q,v,unit(np.cross(v,UP)),.077-.015*t,'1b1d29' if k%2 else '28232d')
            for k in range(6):
                q=s*X*.063*k+.024*UP
                quill(q,s*X*.216-Z*.189,unit(s*X+Z),.08,'39313c')
    m.at()
    m.chunk=0
