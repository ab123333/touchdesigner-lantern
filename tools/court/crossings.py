"""Input replay for the open routes. Fixture starts can be placed at a junction;
from the first input onward these runs use normal movement, actions and damage.
"""
import json
import argparse
from hike import Walk,M
from pathlib import Path
import math

class Expedition(Walk):
    def __init__(self,folder,hz=30,record=None,start=None):
        self.g=M.Pilgrimage(Path(folder)/'Region.npz')
        self.dt=1./hz
        self.record=record
        self.trace=[]
        self.count=0
        if start is not None:
            g=self.g
            g.x,_,g.z=start
            g.y=g.last_floor=M.heath_height(g.x,g.z)
            g._broadphase()
            g.refresh()

    def go(self,x,z,run=True,stop=.53,avoid=False):
        g=self.g
        frame=int(5./self.dt)
        for k in range(int(55./self.dt)):
            dist=math.hypot(x-g.x,z-g.z)
            if dist<stop:return
            yaw=math.atan2(x-g.x,z-g.z)
            if k>frame and k%frame==0:
                gap=math.hypot(g.x-self.trace[-frame][1],g.z-self.trace[-frame][3])
                if gap<.44:
                    n=[w for w in g.walls if w[0]-1.5<g.x<w[1]+1.5 and w[2]-1.5<g.z<w[3]+1.5]
                    raise AssertionError((x,z,'blocked',self.trace[-1],n[:2]))
            self.feed(dy=-1.,look_x=self.aim(yaw),dash=run)
        raise AssertionError((x,z,'timeout',self.trace[-1]))

    def ride(self):
        self.feed()
        if self.g.mount:return
        self.feed(ride=True)
        self.feed()
        assert self.g.mount,(self.trace[-1],self.g.combat_hold)

    def walk_road(self,road):
        self.ride()
        for x,_,z in road[1:]:self.go(x,z)

    def salt(self,back=False):
        """West ascent, one gap, movable barrier and an optional return trip."""
        g=self.g
        self.go(-23.,-553.,False,.21)
        self.go(-50.,-553.,False,.22)
        self.go(-50.,-592.,False,.22)
        assert g.on_walkway and g.y>85.2,self.trace[-1]
        self.go(-29.1,-592.,True,.14)
        self.feed(accept=True,dy=-1.,look_x=self.aim(math.pi*.5),dash=True)
        self.go(-4.26,-592.,True,.37)
        self.feed()
        assert g.focus==364 and not g.salt_open,self.trace[-1]
        self.feed(**({'use':True} if back else {'snap':True}))
        assert g.salt_open and g.ashes==2,self.trace[-1]
        self.go(30.,-592.,False,.23)
        self.go(30.,-547.,False,.18)
        self.go(.2,-547.,False,.21)
        assert abs(M.heath_height(g.x,g.z)-g.y)<.19,self.trace[-1]
        if not back:return
        self.go(30.,-547.,False,.31)
        self.go(30.,-592.,False,.31)
        self.go(-25.,-592.,True,.14)
        self.feed(accept=True,dy=-1.,look_x=self.aim(-math.pi*.5),dash=True)
        self.go(-50.,-592.,True,.23)
        self.go(-50.,-553.,False,.23)
        self.go(-21.11,-553.,False,.26)
        assert abs(M.heath_height(g.x,g.z)-g.y)<.19,self.trace[-1]

    def tower(self,stairs):
        x,y,z=M.LIGHTHOUSE
        if not stairs:
            self.go(x,z,False)
            self.touch(322)
            while self.g.motion:self.feed()
        else:
            self.go(x,z-7.53,False)
            for i in range(1,361):
                a=i*math.tau/120.
                self.go(x+7.53*math.sin(a),z-7.53*math.cos(a),False,.19)
            self.go(x+1.,z-6.,False,.18)
        assert abs(self.g.y-y-39.)<.19,self.trace[-1]
        self.go(x,z+3.)
        self.feed()
        assert self.g.focus==324,self.trace[-1]
        self.feed(snap=True)
        assert self.g.brand&2
        self.go(x,z+1.21)
        self.touch(323)
        if stairs:
            while self.g.motion:self.feed()
            self.touch(323)
        while self.g.motion:self.feed()
        assert abs(self.g.y-y)<.2

    def chime(self):
        self.go(-319.,-289.,False)
        self.go(-329.3,-289.,False)
        assert self.g.focus==320,self.trace[-1]
        self.feed(snap=True)
        self.go(-319.,-289.)
        self.go(-319.,-275.)
        self.go(-308.,-275.)
        self.feed()
        assert self.g.focus==321,self.trace[-1]
        self.feed(snap=True)
        assert self.g.brand&1

def benchmark(folder,hz):
    errors=[]
    for name,_,route in M.COAST_ROADS:
        q=Expedition(folder,hz,start=route[0])
        try:
            q.walk_road(route)
            print(name,'OK',round(q.g.travel),q.g.hp,q.g.falls,q.g.mount,flush=True)
        except AssertionError as ex:
            print(name,'FAIL',ex,flush=True)
            errors.append(name)
    for name,p,fun in (
        ('salt',(-21.,0.,-553.),lambda q:q.salt()),
        ('return',(-21.,0.,-553.),lambda q:q.salt(True)),
        ('spiral',(321.,0.,-296.),lambda q:q.tower(True)),
        ('lift',(321.,0.,-296.),lambda q:q.tower(False)),
        ('two-bells',(-319.,0.,-302.),lambda q:q.chime())):
        q=Expedition(folder,hz,start=p)
        try:
            fun(q)
            print(name,'OK',round(q.g.travel),q.g.hp,q.g.falls,q.g.brand,flush=True)
        except AssertionError as ex:
            print(name,'FAIL',ex,flush=True)
            errors.append(name)

    if errors:raise AssertionError(('unreachable',errors))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('world',type=Path)
    p.add_argument('--hz',type=int,default=30)
    a=p.parse_args()
    benchmark(a.world,a.hz)
