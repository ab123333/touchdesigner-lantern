"""Twisted wayside lindens. Recruited shoots and individual lancet leaves catch the wind."""
from landscape import *
from minster import STONE,COLD,EDGE,DARK


def foliage(m,clouds,rng,count=45):
    if not clouds:return
    parent=np.array(clouds)
    n=len(clouds)*count
    points=np.repeat(parent,count,0)+rng.normal(size=(n,3))*(.291,.154,.271)
    angle=rng.uniform(.0,TAU,n)
    size=rng.uniform(.087,.227,(n,1))
    along=np.column_stack((np.sin(angle),rng.uniform(-1.21,.182,n),np.cos(angle)))*size
    across=np.column_stack((np.cos(angle),rng.uniform(-.25,.57,n),-np.sin(angle)))*size*rng.uniform(.252,.573,(n,1))
    blades=np.stack((points-along*.41,points-across,points+across,points+along),1)
    up=unit(np.column_stack((np.sin(angle)*.48,np.ones(n),np.cos(angle)*.5)))
    phase=rng.uniform(0.,TAU,len(clouds))
    wind=np.repeat(np.column_stack((rng.uniform(.49,1.16,len(clouds)),phase)),count*4,0)
    colors=np.array([[148,87,29],[211,136,27],[158,104,26],[241,182,49],[182,126,23]])
    dye=colors[rng.integers(0,len(colors),len(clouds))].repeat(count,0)*rng.uniform(.64,1.13,(n,1))
    uv=np.array([[0.,.5],[.42,1.],[.49,0.],[.9,.52]])*.31
    f=np.array([[[0,1,2],[2,1,3]]])+np.arange(n)[:,None,None]*4
    m.add(blades,f,np.repeat(up,4,0),np.tile(uv,(n,1)),np.repeat(dye,4,0),mat=5,
          at3=wind,glow=np.repeat(rng.uniform(.163,.371,n),4),rough=.79,depth=.31)


def necropolis(m,rng):
    m.at(mat=10)
    # Weathered stelae lean away from the pass and cast glancing shadows.
    for x,z,a,rows in ((7.72,35.,1.,3),(-6.7,48.,2.71,3),(-44.,92.,1.18,2),
                       (36.,70.,.87,3),(-24.,172.,.5,2),(3.5,180.,.731,2)):
        for j in range(rows*5):
            dx=x+(j%5-2.)*1.32+rng.normal()*.28
            dz=z+(j//5-.5)*2.15+rng.normal()*.28
            y=heath_height(dx,dz)
            if y<45. or trails(np.array([dx]),np.array([dz]))[0]<2.41:continue
            m.at((dx,y,dz),ry(a+rng.normal()*.25)@rz(.14*rng.normal()),rng.uniform(.63,1.21))
            m.box((0.,.43,0.),(.669,1.51,.194),COLD,mat=10)
            m.profile([(1.17,.339,.113),(1.318,.249,.101),(1.493,.011,.046)],STONE,8,mat=2)
            m.box((0.,.327,0.),(.79,.181,.317),EDGE,mat=2)
            m.torus((0.,.923,-.113),.173,.025,DARK,rx(PI*.5),14,5,mat=1)
            m.box((0.,.847,-.135),(.058,.57,.037),DARK,mat=1)
