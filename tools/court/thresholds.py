"""Street-scale fittings on both sides of the mainland tide stores.

The wall and its door are already part of the instanced storehouse. These
pieces are set out from each actual opening in metres, so a handle, lamp
or hinge stays hand-sized even on a tall gable.
"""
import math

import numpy as np

from filigree import AGED, ALLOY, BRASS, COPPER_GREEN, FERROUS, GILT, UP, X, Z, ry
from survey import sample
from wayside import oil_lamp


def light_arm(m,s,w,h):
    x=s*1.773*w
    y=.157+h*1.764
    edge=.172*w
    at=np.array((x,y+.385,-edge-.476))
    m.dress((x,y+.264,-edge*.413),(.152,.601,edge*1.174+.064),FERROUS,cut=.016,**AGED)
    for level in (.031,.471):
        m.rod((x,y+level,-edge-.029),(x,y+level,-edge-.071),.029,ALLOY,8,.023,**GILT)
    m.rod((x,y+.382,-edge),at,.031,FERROUS,9,**AGED)
    m.rod((x,y+.088,-edge),at+Z*.082,.023,COPPER_GREEN,9,**AGED)
    m.rod(at,at-Z*.092,.043,ALLOY,10,.029,**GILT)
    oil_lamp(m,at-UP*.326,bracket=at,strength=14.43)


def hinges(m,w,h):
    for side in (-1.,1.):
        for t in (1.057,2.517):
            x=side*1.097*w
            y=.157+(t-.597)*h
            p=np.array([x,y,.055*w])
            m.rod(p-UP*.144,p+UP*.144,.041,FERROUS,11,**AGED)
            for k in (-1.,1.):
                m.rod(p+UP*(k*.11),p+UP*(k*.157),.053,BRASS,9,.039,**GILT)
            m.rod(p,p+Z*.158,.034,FERROUS,10,**AGED)
            m.dress(p+X*side*.094,(.217,.106,.037),FERROUS,cut=.012,**AGED)


def cobbles(m,rng,x,y,z,a,w,bed):
    # Follow the actual support on the sloping edge. Avoid a raised collision
    # surface at the sole of a foot walking across the stones.
    positions=[]
    sizes=[]
    turns=[]
    values=[]
    for j in range(5):
        for i in range(-3,4):
            if j>0 and rng.random()<.067*j+.043*abs(i):continue
            u=(i+.5*(j%2))*.432*w
            v=(-.433-.324*j)*w
            fx,fz=(ry(a)@np.array([u,.0,v]))[[0,2]]
            ground=float(sample(bed,x+fx,z+fz))-y
            if abs(ground)>.114:continue
            positions.append((u,ground-.071+rng.uniform(-.011,.009),v))
            sizes.append((rng.uniform(.374,.414)*w,.166,rng.uniform(.259,.309)*w))
            turns.append(ry(rng.uniform(-.047,.047)))
            values.append(rng.choice(['70695a','7a725d','807760','635c50']))
    for pt,size,r,tint in zip(positions,sizes,turns,values):
        m.dress(pt,size,tint,r,mat=0,cut=.018,weather=.242,tile=1.54)


def stores(m,surface):
    m.zone=1
    rng=np.random.default_rng(810057)
    for j,(region,k,tower,x,y,z,a,w,h) in enumerate(surface['settlements']):
        if tower:continue
        m.chunk=5300+j
        for rear in (0,1):
            angle=a+rear*math.pi
            p=np.array([x,y,z])-ry(angle)@Z*(6.207*w)
            m.at(p,angle)
            cobbles(m,rng,*p,angle,w,surface['height'])
            hinges(m,w,h)
            # Older quay houses lost their landward lamps.
            if not rear or (j+region)%3:
                light_arm(m,1. if (j+rear)%2 else -1.,w,h)
    m.chunk=0
    m.at()
