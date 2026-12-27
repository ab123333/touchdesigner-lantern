"""Visit both side galleries, ring the bell and ride home using player inputs."""
from crossings import Expedition
from passage import Journey,ROUTES
from pathlib import Path
import math
import argparse

class ChoirWalk(Expedition):
    def wait(self,amount):
        for _ in range(round(amount/self.dt)):self.feed()

    def arrive(self):
        self.walk(-17.,-534.,run=True)
        self.walk(5.,-534.,run=True)
        assert abs(self.g.y-66.)<.01,self.trace[-1]
        self.walk(5.,-514.,run=True)
        self.walk(14.,-514.,run=True)
        assert self.g.focus==370,self.trace[-1]

    def use(self,k,gesture):
        self.feed()
        assert self.g.focus==k,(k,self.trace[-1])
        self.feed(**{gesture:True})
        self.feed()
        while self.g.motion:self.feed()

    def crossing(self,dir):
        # Cross a two metre hole near the south reliquary in either direction.
        self.walk(14.,-523.65 if dir>0 else -520.43,run=True,stop=.21)
        self.feed(accept=True,dy=-1.,look_x=self.aim(.0 if dir>0 else math.pi),dash=True)
        self.walk(14.,-514. if dir>0 else -526.35,run=True)
        self.wait(.31)
        assert self.g.grounded and self.g.y==74.,self.trace[-1]

    def upper(self,gesture='snap',relic=True):
        self.use(370,gesture)
        if relic:
            self.crossing(-1)
            self.use(372,'use')
            self.crossing(1)
        self.walk(14.,-505.81,run=True)
        self.feed(**{gesture:True})
        assert self.g.chapel.brake>3.5
        self.walk(14.,-495.27,run=True)
        self.use(371,'use')
        self.walk(14.,-514.,run=True)
        assert not self.g.bell_hits
        self.use(370,'use')
        self.walk(23.,-514.,run=True)
        self.walk(23.,-534.,run=True)
        self.walk(14.,-534.)
        self.use(373,gesture)
        assert self.g.chapel.marks==(7 if relic else 5),self.trace[-1]
        self.walk(8.,-534.)
        self.use(374,'use')
        self.walk(5.,-534.)
        self.use(374,'use')
        assert self.g.grounded and self.g.y==66.,self.trace[-1]
        self.walk(-17.,-534.,run=True)
        assert 60.<self.g.y<61. and not self.g.mount


class PilgrimWalk(ChoirWalk,Journey):
    """One unbroken trip. Leave the overlook, earn the answer, spend it in all three fights."""
    def pilgrimage(self):
        self.walk_road(ROUTES['pilgrim'][:5])
        self.go(-17.,-538.)
        self.leave_saddle()
        self.arrive()
        self.upper('snap',True)
        g=self.g
        assert g.chapel.marks==7 and g.ashes==3
        self.feed(journal=True)
        self.feed()
        assert g.atlas and g.recall_id==0 and g.map_open
        self.feed(use=True)
        self.feed()
        assert g.chapel.marks==7 and not g.map_open and g.z<-700.
        # Travel puts us beside the brazier. Clear its plinth to the south
        # before following the coastal road out of the overlook.
        self.go(.0,-710.,False)
        result=self.run('shore')
        assert g.chapel.marks==7 and g.won
        return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--hz',type=int,nargs='+',default=[24,30,60,120])
    p.add_argument('--pilgrimage',action='store_true')
    a=p.parse_args()
    for hz in a.hz:
        if a.pilgrimage:
            answers=[]
            def record(g,key):
                if any(name=='answer' for name,i in g.combat_events):
                    answers.append((g.duelling.name,round(g.clock,2)))
            run=PilgrimWalk(a.folder,hz,record)
            print(hz,run.pilgrimage(),'answers',answers,flush=True)
            assert len({name for name,_ in answers})==3,answers
            continue
        for gesture,relic in [('snap',True),('torch',False)]:
            run=ChoirWalk(a.folder,hz,start=(-17.,60.,-538.))
            run.arrive()
            run.upper(gesture,relic)
            g=run.g
            print(hz,gesture,round(g.travel,2),round(g.clock,2),'marks',g.chapel.marks,'hp',g.hp,'bottles',g.charges,'falls',g.falls,'bell hits',g.bell_hits)
