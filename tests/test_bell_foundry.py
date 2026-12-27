"""Run the real embedded physics and GPU palette without a TD licence."""
import math
from pathlib import Path
from runpy import run_path

import numpy as np
import pytest


ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'touchdesigner/storybook/sump'
sources=[ROOT/'src/tdmotion/sump.py']+[SITE/(n+'.py') for n in
        ('props','wardens','night','foundry','masonry','mesh')]
runtime={}
exec(compile('\n'.join(p.read_text(encoding='utf-8') for p in sources),'sump_mesh','exec'),runtime)
Level=runtime['BellFoundry']
walk=run_path(str(ROOT/'tools/sump_walk.py'))['walk']


def tick(s,n=1,**buttons):
    cues=[]
    for _ in range(n):
        s.advance(1/60,buttons)
        cues+=s.combat_events
    return cues


def place(s,x,y,z):
    s.x,s.y,s.z=x,y,z
    s.last_floor,s.vy,s.grounded=y,0.,True
    s.yaw=s.heading=0.
    s.motion=None
    s.refresh()


def threshold():
    s=Level()
    s.door=s.west=s.east=True
    s.anim[9]=1.
    place(s,0.,-15.,-20.6)
    tick(s,1,torch=True)
    return s


@pytest.mark.parametrize('fps,mask',[(24,0),(30,15),(60,8)])
def test_full_descent_with_normal_controller_axes(fps,mask):
    s=Level()
    s.relics=mask
    cues=[]
    heights=set()
    for b in walk(s,collect=True):
        s.advance(1/fps,b)
        cues.extend(k for k,_ in s.combat_events)
        if s.grounded and s.in_foundry:heights.add(s.y)
    assert s.won and s.camp==3 and s.link and s.boss.hp==0
    assert s.falls==s.deaths==0 and s.ringing>=1.38
    assert s.west and s.east and s.short_w and s.short_e
    assert {'counter','stagger','ring','lock','kill'}<=set(cues)
    assert all(rect[4] in heights for rect in runtime['STEPS'])


def test_the_old_exit_cannot_skip_the_forge_or_the_smith():
    s=threshold()
    assert not s.prompt and s.camp==1
    place(s,0.,-15.,-17.84)
    assert s.prompt!=13 and s.focus!=30
    tick(s,8,use=True)
    assert not s.won
    place(s,0.,-32.75,-23.45)
    tick(s,55,dy=1.)
    assert s.z> -25. and not s.link
    place(s,0.,-32.75,-35.3)
    assert s.prompt==22
    tick(s,1,use=True)
    assert not s.won and s.ringing<0.
    assert s.notice==14


def test_risk_route_carries_one_spare_flask_after_falling():
    s=threshold()
    tick(s,70,dy=1.)
    assert s.fracture[0]>0. and s.prompt==17
    tick(s,use=True)
    assert s.treasure and s.charges==2
    tick(s,80)
    assert s.falls==1 and s.camp==1 and s.grounded and s.charges==2
    assert s.fracture==[-1.,-1.] and s.lit
    assert s.yaw==math.pi and s.y==-15.
    tick(s,76,dy=-1.)
    assert s.prompt!=17 and s.charges==2


def test_stable_inside_lip_and_mid_lamp_reset():
    s=threshold()
    place(s,4.65,-23.25,-38.84)
    tick(s,use=True)
    tick(s,14,dy=-1.)
    tick(s,80,dx=-1.)
    assert s.grounded and s.y==-24.9 and s.fracture[1]<0.
    tick(s,15,dy=1.)
    assert s.fracture[1]>0.
    tick(s,124)
    assert s.falls==1 and s.camp==2 and s.y==-23.25
    assert s.yaw==pytest.approx(-math.pi/2) and s.alive
    assert s.fracture==[-1.,-1.]


def test_chain_return_is_bidirectional_and_unlocked_gate_survives_death():
    s=threshold()
    place(s,1.71,-32.75,-22.76)
    assert s.prompt==19
    tick(s,use=True)
    tick(s,60)
    assert s.link and s.camp==3 and s.seal_age==1.
    tick(s,52,dx=-1.)
    assert s.prompt==21
    tick(s,use=True)
    tick(s,212)
    assert s.y==-15. and s.prompt==20 and s.motion is None
    tick(s,use=True)
    tick(s,212)
    assert s.y==-32.75 and s.prompt==21
    tick(s,1,reset=True)
    assert s.link and s.camp==3 and s.y==-32.75 and s.grounded


def test_steam_burst_and_delay_do_not_tick_on_the_map():
    s=threshold()
    active=runtime['jet_state']
    assert [active(1,clock)[0] for clock in (4.,4.62,5.1,5.9)]==[1.,0.,1.,0.]
    place(s,*runtime['JET_SITES'][0])
    s.clock=4.2
    tick(s,journal=True)
    before=s.clock
    tick(s,61)
    assert s.clock==before and s.hp==100
    events=tick(s,journal=True)
    assert ('steam',-1) in events and s.hp==72
    tick(s,56)
    assert s.hp==72


def test_roll_iframes_or_moving_out_avoid_a_pressure_jet():
    s=threshold()
    place(s,7.6,-18.35,-25.34)
    s.clock=4.1
    tick(s,35,dy=1.,dodge=True)
    assert s.hp==100


def test_animation_and_collision_share_the_crumble_and_chain_clocks():
    s=threshold()
    bones=np.zeros((56,3,4))
    data=runtime['transforms'](s,bones)
    assert data.shape==(144,3,4) and np.isfinite(data).all()
    assert not data[123].any() and data[119,0,3]==1.
    s.fracture[0]=1.4
    s.link=True
    tick(s,60)
    b=runtime['transforms'](s,bones)
    assert b[123,0,0]==1. and b[122,1,3]>4.
    assert s.floor(0,-14.9,-26)<-30. and not b[126].any()
    assert np.isfinite(b).all()


def test_failed_shortcut_jumps_do_not_reach_a_deeper_floor():
    s=threshold()
    place(s,7.3,-18.35,-27.7)
    tick(s,50,dy=1.)
    assert s.falls==1 and s.y==-15. and s.camp==1
    tick(s,1,reset=True)
    assert s.falls==1 and s.camp==1 and s.hp==s.max_hp


def test_all_three_toolboxes_reinforce_the_bridge_and_keep_the_fourth_charge():
    s=threshold()
    place(s,4.65,-23.25,-38.84)
    assert s.prompt==18
    s.found.update(p[1] for p in runtime['FIXTURES'] if p[0]=='cache')
    assert len(s.found)==3
    s.vials.update((0,1))
    s.treasure=True
    s.refresh()
    assert s.prompt==24
    tick(s,use=True)
    assert s.reinforced and s.camp==2 and s.charges==4 and s.notice==16
    place(s,0.,-24.9,-39.5)
    tick(s,140)
    assert s.grounded and s.fracture[1]<0. and not s.falls
    tick(s,1,reset=True)
    assert s.reinforced and s.camp==2 and s.charges==4


def test_a_fresh_snap_rings_once_only_when_lit_and_the_smith_is_down():
    s=threshold()
    place(s,0.,-32.75,-35.34)
    tick(s,snap=True)
    assert s.ringing<0.
    s.boss.hp=0
    s.lit=False
    s.refresh()
    assert s.prompt==23
    tick(s,snap=True)
    assert s.lit and s.ringing<0.
    tick(s)
    cues=tick(s,100,snap=True)
    assert s.won and cues.count(('ring',4))==1


@pytest.mark.parametrize('guard_age, timer, wave',[(.1,.94,False),(.36,.72,True)])
def test_a_perfect_parry_cancels_the_slam_but_a_block_only_stops_the_hammer(guard_age,timer,wave):
    s=threshold()
    f=s.boss
    place(s,f.x,f.y,f.z+1.75)
    s.heading=math.pi
    s.defending=True
    s.guard_age=guard_age
    s.invulnerable=0.
    f.heading=0.
    f._act('attack',f.swing)
    s._struck(4,f)
    assert s.hp==100 and s.counter==timer
    assert (s.wave>=0.)==wave
    s._swing(True)
    assert s.countering and not s.counter


def test_wheels_start_separately_with_their_own_valves_and_pause_on_map():
    s=Level()
    tick(s,40)
    assert s.spins==[0.,0.]
    s.west=True
    tick(s,60)
    assert s.spins[0]>0. and not s.spins[1]
    s.east=True
    tick(s,45)
    assert all(s.spins)
    before=list(s.spins)
    tick(s,journal=True)
    tick(s,60)
    assert s.spins==before


@pytest.mark.parametrize('x,y,z,yaw,ledge',[
    (6.91,-18.35,-25.31,3.02,1),
    (-7.7,-28.,-35.68,0.,7),
])
def test_ledge_does_not_hide_hero_at_a_steam_wait_and_never_changes_user_look(x,y,z,yaw,ledge):
    s=threshold()
    place(s,x,y,z)
    s.yaw=yaw
    s.pitch=.355
    slab=runtime['STEPS'][ledge]
    for _ in range(16):
        s.clock+=1/30
        eye,dist,_,pitch=runtime['camera'](s)
    # The ray from the avatar's lower leg to the camera clears the slab rim.
    edge=slab[2 if x>0 else 3]
    alpha=(edge-z)/(eye[2]-z)
    assert 0.<alpha<1. and dist>3.8
    assert y+.32+alpha*(eye[1]-y-.32)>slab[4]
    assert .355<pitch<.70
    s.yaw+=math.pi
    for _ in range(25):
        s.clock+=1/30
        _,_,_,pitch=runtime['camera'](s)
    assert pitch==pytest.approx(.355,abs=.002) and s.pitch==.355
    s.first=True
    assert runtime['camera'](s)[1]==0.
