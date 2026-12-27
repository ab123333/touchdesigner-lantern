"""Whole expedition replay. Begin at the overlook, finish at the bell.
Used only by QA. Run with the same Region.npz that ships in Court/.
"""
from crossings import Expedition,M
from tools.sump_walk import walk,descent
from pathlib import Path
import argparse
import math

ROUTES={name:line for name,_,line in M.COAST_ROADS}

class Journey(Expedition):
    def beat(self,seconds):
        for _ in range(round(seconds/self.dt)):self.feed()

    def touch_fire(self,i):
        x,y,z=M.trail_camp(i)
        self.go(x,z)
        self.beat(2.14 if self.g.combat_hold>0 else .24)
        self.touch((300+i) if i<9 else 200+i-9)
        assert self.g.hearth==i,(i,self.trace[-1],self.g.combat_hold)

    def leave_saddle(self):
        if self.g.mount:
            self.feed()
            self.feed(ride=True)
            self.feed()

    def reach_pass(self):
        self.walk_road(ROUTES['pilgrim'])
        self.go(.0,.0)
        assert not self.g.wild and not self.g.mount

    def enter_from_east(self):
        self.trail(M.PILGRIM[2:4])
        self.walk(5.,30.)
        self.fight(0)
        self.trail(M.PILGRIM[4:])
        self.walk(-3.62,50.26)
        self.touch(201)
        self.trail(M.EAST_WAY[1:3])
        self.walk(39.,68.)
        self.fight(1)
        self.walk(47.,82.)
        self.walk(47.,96.,hush=True)
        self.fight(2)
        self.walk(46.41,106.28)
        if not self.g.brand&2:self.touch(213)
        self.walk(43.73,110.38)
        self.trail(M.EAST_SPIRE[2:])
        self.walk(10.,116.,hush=True)
        self.walk(7.,116.)
        self.fight(6)
        self.walk(2.42,114.81)
        self.touch(202)
        self.walk(-2.,108.8)
        self.touch(214)
        self.walk(.0,115.)
        if not self.g.brand&1:
            self.walk(-10.,116.)
            self.walk(-35.,116.)
            self.walk(-44.,111.)
            self.fight(3)
            self.walk(-51.21,99.78)
            self.feed(snap=True)
            self.trail(M.WEST_KIRK[3:])
            self.walk(-10.,116.)
            self.walk(-6.,116.)
            self.fight(6)
            self.walk(-2.,108.8)
            self.walk(.0,115.)
            self.walk(2.42,114.81)
            self.touch(202)
        assert self.g.brand==3,self.trace[-1]

    def king(self,shortcut):
        self.walk(0.,118.)
        self.walk(0.,129.)
        self.walk(0.,151.,hush=True,run=True)
        self.trail(M.WIND_STAIR[1:3])
        self.touch(216)
        self.walk(-16.,181.)
        self.walk(-7.,185.9)
        self.fight(4)
        self.walk(0.,190.)
        if shortcut:
            self.walk(3.84,193.18)
            self.touch(218)
        else:
            self.walk(.0,194.79)
            self.touch(217)
        assert not self.g.outside and self.g.in_foundry==shortcut

    def orbits(self):
        self.go(*M.ARMILLARY[::2])
        self.leave_saddle()
        for p in (M.VESPERS,M.LIGHTHOUSE):
            self.feed(look_x=self.aim(math.atan2(p[0]-self.g.x,p[2]-self.g.z)))
            self.touch(326)
        assert self.g.lens==3

    def windmill(self):
        self.walk_road(ROUTES['winter'][:7])
        self.leave_saddle()
        self.go(-222.,-661.)
        self.fight(10)
        self.go(-224.,-661.)
        self.touch(325)
        self.touch_fire(1)
        self.go(-222.,-664.)

    def seaside(self):
        self.windmill()
        self.walk_road(ROUTES['winter'][6:12])
        self.leave_saddle()
        self.fight(8)
        self.go(-391.,-507.)
        self.fight(7)
        self.go(-391.,-495.7)
        self.touch(336)
        self.go(-388.7,-495.7)
        self.go(-388.7,-491.5)
        self.go(-391.,-478.)
        self.walk_road(ROUTES['winter'][13:-1])
        self.touch_fire(2)
        self.chime()
        self.go(-319.,-282.)
        self.fight(9)
        self.beat(1.94)
        self.walk_road(ROUTES['ferry'])
        self.orbits()
        self.touch_fire(3)
        self.go(12.,-363.)
        self.walk_road(ROUTES['artisan'][:-1])
        self.go(308.,-295.6)
        self.touch_fire(4)
        self.go(321.,-296.)
        self.tower(False)
        self.go(321.,-271.)
        self.walk_road(ROUTES['cinder'][7:17])
        self.go(221.,-51.)
        self.leave_saddle()
        self.fight(13)
        self.fight(14)
        self.go(219.,-40.)
        self.go(219.,-33.)
        self.go(221.7,-33.)
        self.touch(333)
        self.go(219.,-33.)
        self.go(219.,-42.)
        self.touch_fire(8)
        self.go(208.,-47.)
        self.go(196.,-37.)
        self.walk_road(ROUTES['cinder'][18:])
        self.fight(2)
        self.walk(45.72,104.21)
        self.walk(43.73,110.38)
        self.trail(M.EAST_SPIRE[2:])
        self.walk(10.,116.,hush=True)
        self.walk(7.,116.)
        self.fight(6)
        self.walk(2.42,114.81)
        self.touch(202)
        self.walk(-2.,108.8)
        self.touch(214)
        self.walk(.0,115.)

    def finish(self,shortcut):
        g=self.g
        assert not g.outside
        self.feed(snap=True)
        for key in (descent(g) if shortcut else walk(g,collect=True)):
            self.feed(**key)
        assert g.won and g.brand==3
        return dict(seconds=round(g.clock,2),metres=round(g.pilgrim_steps,2),kills=g.kills,
                    health=g.hp,hearths=bin(g.kindled).count('1'),tempering=g.bond,scars=sorted(g.scars),
                    bottles=g.charges,winch=g.winch,wind=g.wind_song,lens=g.lens,
                    valves=(g.west,g.east),bell_hits=g.bell_hits,won=g.won,
                    falls=g.falls,deaths=g.deaths)

    def run(self,route,shortcut=False):
        if route=='shore':
            self.seaside()
            self.king(shortcut)
        else:
            self.reach_pass()
            if route=='east':
                self.enter_from_east()
                self.king(shortcut)
            else:self.west_first(shortcut)
        return self.finish(shortcut)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--hz',type=int,default=30)
    parser.add_argument('--route',choices=('west','east','shore'),default='shore')
    parser.add_argument('--shortcut',action='store_true')
    a=parser.parse_args()
    q=Journey(a.folder,a.hz)
    try:print(a.hz,a.route,q.run(a.route,a.shortcut))
    except Exception:
        print(q.trace[-1],[(i,f.hp,f.action,round(f.x,2),round(f.z,2)) for i,f in enumerate(q.g.foes) if math.hypot(f.x-q.g.x,f.z-q.g.z)<20.])
        raise
