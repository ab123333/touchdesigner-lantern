"""Play the open approach with ordinary control frames. No teleport, no damage exemption."""
import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.court import source

M=source.load()


class Walk:
    def __init__(self,hz=30,record=None):
        self.g=M.AshenCourt()
        self.dt=1./hz
        self.record=record
        self.trace=[]
        self.count=0

    def feed(self,**kw):
        g=self.g
        self.count+=1
        g.advance(self.dt,kw)
        self.trace.append((self.count,g.x,g.y,g.z,g.action,g.grounded,g.hp,g.focus,g.falls,g.deaths,kw))
        if self.record:self.record(g,kw)
        if g.deaths or g.falls:
            raise AssertionError(('death',g.deaths,g.falls,self.trace[-1]))

    def aim(self,angle):
        return math.remainder(angle-self.g.yaw,math.tau)/self.g.MOUSE_RADIANS

    def walk(self,x,z,*,gap=False,hush=False,stop=.29,run=False):
        g=self.g
        jump=False
        for _ in range(int(42./self.dt)):
            dx,dz=x-g.x,z-g.z
            dist=math.hypot(dx,dz)
            if dist<stop:return
            cmd=dict(dy=-1.,look_x=self.aim(math.atan2(dx,dz)),dash=run)
            if gap and not jump and g.z>74.85:
                cmd['accept']=True
                jump=True
            idx=g.hand_bell
            if hush and idx>=0 and g.spark_wait<=0.:
                i,t,_,_=M.BELL_SWINGS[idx]
                near=M.across_span(i,t)
                if math.hypot(near[0]-g.x,near[2]-g.z)<3.74:cmd['snap']=True
            self.feed(**cmd)
        raise AssertionError(('blocked',x,z,self.trace[-1]))

    def trail(self,road,**flags):
        for p in road:self.walk(p[0],p[2],**flags)

    def touch(self,focus):
        g=self.g
        for _ in range(int(2./self.dt)):
            if g.action=='idle' and g.focus==focus and g.grounded:break
            self.feed()
        assert g.focus==focus,(g.focus,focus,self.trace[-1])
        self.feed(use=True)
        self.feed()

    def fight(self,index):
        g=self.g
        f=g.foes[index]
        if hasattr(f,'duel'):
            from tools.court.trial import Reader
            drill=Reader()
            for _ in range(int(74/self.dt)):
                if not f.alive:break
                self.feed(**drill.play(g,f))
            assert not f.alive,('encounter',f.name,f.hp,self.trace[-1],drill.count)
            for _ in range(round(1.36/self.dt)):self.feed()
            if g.hp<74 and g.charges:
                self.feed(heal=True)
                for _ in range(int(1./self.dt)):self.feed()
            return
        for it in range(int(38/self.dt)):
            if not f.alive:break
            dx,dz=f.x-g.x,f.z-g.z
            r=math.hypot(dx,dz)
            angle=math.atan2(dx,dz)
            b={}
            if g.locked<0:
                b['look_x']=self.aim(angle)
                if g._visible(f) and r<8.5:b['lock']=True
            if g.action=='idle':
                if f.action=='windup' and r<3.02:
                    if f.action_duration-f.action_t<.043:b['guard']=True
                elif f.action=='attack':
                    if f.phase01>.11:b['guard']=True
                elif r>2.02:
                    b['dy']=-1.
                elif g.stamina>26:
                    b['heavy']=True
                if f.action=='attack' and f.phase01>.43 and g.stamina>26:b['heavy']=True
            self.feed(**b)
        assert not f.alive,('no kill',index,f.x,f.y,f.z,f.hp,self.trace[-1])
        for i in range(int(1.18/self.dt)):
            self.feed()
        if g.hp<74 and g.charges:
            self.feed(heal=True)
            for _ in range(int(1./self.dt)):self.feed()

    def west_first(self,shortcut=False):
        g=self.g
        self.trail(M.PILGRIM[2:4])
        self.walk(5.,30.)
        self.fight(0)
        self.trail(M.PILGRIM[4:])
        self.walk(-3.62,50.26)
        self.touch(201)
        self.trail(M.WEST_WAY[1:2])
        self.fight(5)
        self.trail(M.WEST_WAY[2:])
        self.walk(-37.,86.,gap=True)
        self.walk(-44.,90.)
        self.fight(3)
        self.walk(-51.21,99.78)
        self.feed(snap=True)
        assert g.brand==1,('west',self.trace[-1])
        self.trail(M.WEST_KIRK[3:])
        self.walk(-10.,116.)
        self.walk(-6.,116.)
        self.fight(6)
        self.walk(-2.,108.8)
        self.touch(214)
        self.walk(.0,115.)
        self.walk(2.42,114.81)
        self.touch(202)
        self.walk(10.,116.)
        self.walk(32.,116.,hush=True)
        self.walk(38.,114.)
        self.walk(43.7,109.6)
        self.fight(2)
        self.walk(46.41,106.28)
        self.touch(213)
        assert g.brand==3
        self.walk(43.73,110.38)
        self.trail(M.EAST_SPIRE[2:])
        self.walk(10.,116.,hush=True)
        self.walk(3.,114.94)
        self.touch(202)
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
        assert not g.outside and g.in_foundry==shortcut and not g.lit
        return dict(frames=self.count,metres=round(g.pilgrim_steps,2),kills=g.kills,tempered=g.bond,
                    travelled=round(g.clock,2),bell_hits=g.bell_hits,winch=g.winch)

if __name__=='__main__':
    for hz in map(int,sys.argv[1:] or [24,30,60]):
        sim=Walk(hz)
        try:print(hz,sim.west_first(hz==30))
        except Exception:
            for row in sim.trace[-20::3]:print(str(row)[:175])
            raise
