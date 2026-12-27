"""Input-only rehearsal for all three encounters. No render or TD dependency.

The actors are seated once at an entrance. Thereafter the rehearsal plays
buttons on a public game clock. Enemy direction, pending ground marks and
elapsed tells are visible to a player. No hit result is changed by this tool.
"""
import math
from collections import Counter
from pathlib import Path
import argparse

class Reader:
    def __init__(self,answer=True):
        self.answer=answer
        self.side=1.
        self.last=None
        self.count=Counter()

    def trace(self,g,f):
        key=f.action,f.duel.move
        if key!=self.last:
            if key[0]=='windup':self.count[key[1]]+=1
            self.last=key
        for name,index in g.combat_events:
            if name in ('counter','block','parry','answer','sear','shock','heavy','hurt','dodge','stagger','kill'):
                self.count[name]+=1

    def play(self,g,f):
        self.trace(g,f)
        b={}
        if not f.alive:return b
        dx=f.x-g.x
        dz=f.z-g.z
        r=math.hypot(dx,dz)
        angle=math.atan2(dx,dz)
        if g.locked<0:
            b['look_x']=math.remainder(angle-g.yaw,math.tau)/g.MOUSE_RADIANS
            if g._visible(f) and r<9.3 and 'lock' not in g.held:b['lock']=True
        v=f.duel
        # Don't light the torch with the wrong hand during a close parry.
        if self.answer and v.open and g.action=='idle' and 'snap' not in g.held:
            return dict(b,snap=True)
        if g.action!='idle':return b
        ahead=math.sin(g.yaw),math.cos(g.yaw)
        right=ahead[1],-ahead[0]
        marks=v.prepared+v.bursts
        def unsafe(o,x,z):
            if o.kind==4:
                delay=math.hypot(x-o.x,z-o.z)/5.5-o.clock
                return not o.hit and -.02<delay<.286
            if o.hit or o.clock<-.92:return False
            return o.inside(x,g.y,z)
        threat=[o for o in marks if unsafe(o,g.x,g.z)]
        if threat:
            # Jump over a ring. Run out of a target circle, cross an open
            # flank to stand at the rear of a line. Edge roll if cornered.
            if any(o.kind==4 for o in threat):
                if g.grounded and 'accept' not in g.held:b['accept']=True
                return b
            active=min(-o.clock for o in threat)
            if active<.193 and g.grounded and g.stamina>21 and 'dodge' not in g.held:
                return dict(b,dx=self.side,dodge=True)
            if g.grounded and any(o.kind==3 for o in threat) and .25<active<.43 and 'accept' not in g.held:
                return dict(b,accept=True)
            def risk(move):
                side,forward=move
                step=1.892 if any(o.kind==2 for o in threat) else 1.497
                x=g.x+(side*right[0]+forward*ahead[0])*step
                z=g.z+(side*right[1]+forward*ahead[1])*step
                wall=any(l-.27<x<h+.27 and a-.27<z<c+.27 and y-1.4<g.y<t-.14
                         for l,h,a,c,y,t in g._walls)
                return (int(wall or abs(g.floor(x,z,g.y+.55)-g.y)>.49),
                        sum(unsafe(o,x,z) for o in marks),math.hypot(f.x-x,f.z-z)-self.side*side*.33)
            moves=((self.side,.0),(-self.side,.0),(.0,1.),(.0,-1.),
                   (.707,.707),(-.707,.707),(.707,-.707),(-.707,-.707))
            q,h=min(moves,key=risk)
            if q:self.side=math.copysign(1.,q)
            return dict(b,dx=q,dy=-h,dash=True)
        if not g.grounded:return b
        if f.action in ('windup','attack') and not v.spell:
            # Front guard during the last 130 ms. An earlier block costs
            # stamina. Avoid making the next attack on a held heavy edge.
            left=(f.action_duration-f.action_t+f.swing*.32 if f.action=='windup'
                  else f.swing*.32-f.action_t)
            if -.022<left<.128 and r<f.reach+1.354:return dict(b,guard=True)
            if left>.0:
                if r>2.162 and left>.31:b['dy']=-1.
                return b
            if left>-.126:return b
        if f.action in ('windup','attack') and v.spell:
            if not marks and r>2.48:b['dy']=-1.
            return b
        if any(o.kind!=4 and not o.hit and o.clock>-.416 for o in marks):
            return b
        if g.hp<49 and g.charges and f.action in ('recover','hurt') and f.phase01<.32:
            return dict(b,heal=True)
        if r>2.057 or not g._visible(f):
            b['dy']=-1.
            if not g._visible(f):b['dx']=self.side
            return b
        if g.stamina>=27. and 'heavy' not in g.held:
            if g.counter>0. or f.action in ('hurt','recover','chase','attack'):
                b['heavy']=True
        return b


def seat(M,folder,role,echo=False,gap=4.207):
    g=M.Pilgrimage(Path(folder)/'Region.npz')
    g.brand=3
    g.grille=1.
    g.chapel.marks=5 if echo else 0
    if role==3:
        g.scars={4}
        g._descend(True)
        g.link=True
        g.seal_age=1.
    f=g.titans[role-1]
    x,y,z=f.home
    z+=gap if role==3 else -gap
    g.x,g.z=x,z
    g.y=g.last_floor=M.vow_floor(g,x,z)
    g.grounded=True
    g.yaw=g.heading=math.pi if role==3 else .0
    g.lit=True
    g.flame=1.
    g._broadphase()
    g.refresh()
    return g,f


def rehearse(M,folder,role,hz,echo,gap=4.207):
    g,f=seat(M,folder,role,echo,gap)
    reader=Reader()
    moves=[]
    for n in range(75*hz):
        if not g.alive or not f.alive:break
        key=reader.play(g,f)
        g.advance(1./hz,key)
        if f.action=='windup' and (not moves or moves[-1]!=f.duel.move):moves.append(f.duel.move)
        if key.get('accept'):reader.count['jump']+=1
    reader.trace(g,f)
    return dict(role=role,hz=hz,echo=echo,elapsed=round(g.clock,2),player=g.hp,enemy=f.hp,
                deaths=g.deaths,falls=g.falls,moves=moves,events=dict(reader.count))

if __name__=='__main__':
    import source
    M=source.load()
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--hz',type=int,nargs='+',default=[24,30,60,120])
    p.add_argument('--roles',type=int,nargs='+',default=[1,2,3])
    p.add_argument('--gap',type=float,default=4.207)
    p.add_argument('--full',action='store_true')
    opts=p.parse_args()
    failed=[]
    for hz in opts.hz:
        for role in opts.roles:
            for echo in [False,True]:
                row=rehearse(M,opts.folder,role,hz,echo,opts.gap)
                if row['enemy'] or not row['player'] or row['falls'] or row['deaths'] or (
                        row['events'].get('answer',0)!=int(echo)):failed.append((hz,role,echo))
                if opts.full:print(row)
                else:print(hz,role,int(echo),row['elapsed'],row['player'],row['enemy'],row['events'])
    assert not failed,failed
