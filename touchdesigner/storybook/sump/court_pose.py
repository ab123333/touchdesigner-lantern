"""Metre-space armour rig. The player's combat clock also drives the weapon."""
import math
import numpy as np


def _cx(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((1.,0.,0.),(0.,c,-s),(0.,s,c)))


def _cy(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((c,0.,s),(0.,1.,0.),(-s,0.,c)))


def _cz(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((c,-s,0.),(s,c,0.),(0.,0.,1.)))


def _cunit(a):
    return a/math.sqrt(max(1.e-12,float(a@a)))


def _bend(a,b,pole,first,second):
    axis=b-a
    span=math.sqrt(float(axis@axis))
    dist=min(max(abs(first-second)+.00001,span),first+second-.00001)
    axis=axis/span if span>1.e-7 else np.array((.0,-1.,.0))
    away=pole-axis*(axis@pole)
    if away@away<1.e-10:
        fallback=np.array((1.,.0,.0)) if abs(axis[0])<.8 else np.array((.0,.0,1.))
        away=fallback-axis*(fallback@axis)
    cross=_cunit(away)
    mid=(dist*dist+first*first-second*second)/(2.*dist)
    return a+axis*mid+cross*math.sqrt(max(0.,first*first-mid*mid))


def _down(a,b):
    y=_cunit(a-b)
    x=_cunit(np.array((1.,.0,.0))-y*y[0]) if abs(y[0])<.977 else _cunit(np.array((0.,.0,1.))-y*y[2])
    z=np.array((x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]))
    return np.column_stack((x,y,z))


def _cease(x):
    x=max(0.,min(1.,x))
    return x*x*(3.-2.*x)


def court_build(slot):
    # Thigh, shin, cuirass, arm, shoulder breadth and head. Long legs and a
    # higher belt give a different silhouette without growing boots or blades.
    if slot==0:return (1.187,1.177,1.132,1.124,1.005,.952)
    if slot==1:return (1.238,1.214,1.161,1.148,1.033,.979)
    if slot==9:return (1.193,1.184,1.148,1.143,1.047,.991)
    if slot==10:return (1.22,1.216,1.171,1.177,1.049,.986)
    if slot==8:return (1.151,1.161,1.113,1.109,.972,.956)
    if slot in (4,7):return (1.185,1.174,1.14,1.128,1.041,.974)
    return (1.204,1.193,1.131,1.117,.998,.951)


def court_scale(slot):
    return (1.,1.61,1.068,1.068,1.177,1.068,1.068,1.177,.99,1.534,1.46)[slot]


def _cadence(g,f,height,walking):
    """Only animation state lives here. Integrate metres, never the TD rate.
    Repeating a packet at the same time cannot advance the gait a second time.
    A warp or a new life starts a fresh contact history."""
    now=g.clock
    speed=min(7.6,max(.0,f.speed/height)) if walking else .0
    step=getattr(f,'_visual_gait',None)
    if step is not None:
        sec,travel,x,z,phase,vel,ux,uz=step
        dt=now-sec
        dist=(f.travel-travel)/height
        if dt==.0 and dist==.0 and x==f.x and z==f.z:
            return phase,vel if walking else .0,ux,uz
        if .0<dt<.26 and .0<=dist<2.1 and (x-f.x)**2+(z-f.z)**2<5.:
            if walking:
                vel+=(speed-vel)*(1.-math.exp(-dt*(18. if speed>vel else 23.)))
                phase=(phase+dist/(1.172+.339*vel))%1.
                if dist>.00001:
                    bearing=math.atan2(f.x-x,f.z-z)-f.heading
                    ux,uz=math.sin(bearing),math.cos(bearing)
            else:vel=.0
            f._visual_gait=now,f.travel,f.x,f.z,phase,vel,ux,uz
            return phase,vel,ux,uz
    phase=(.132+f.travel/(height*(1.172+.339*speed)))%1.
    f._visual_gait=now,f.travel,f.x,f.z,phase,speed,.0,1.
    return phase,speed,.0,1.


def _footprint(phase,speed,gait,running):
    # During support, the grounded sole travels backwards by the exact
    # displacement of the pelvis. A Hermite return matches both velocities.
    stance=.594-.293*running
    length=1.172+.339*speed
    if phase<stance:
        lead=length*(.5*stance-phase)
        up=.0
        tip=.0
    else:
        u=(phase-stance)/(1.-stance)
        lead=length*(.5*stance*(2.*_cease(u)-1.)-(1.-stance)*u*(1.-u)*(1.-2.*u))
        lift=math.sin(math.pi*u)
        up=lift*lift*(1.191-.417*u)
        tip=lift*(.114+.517*running)*math.cos(3.61*u-.463)
    return lead*gait,up*gait,tip*gait


def _strike(f):
    """Weight, travel, torso twist, blade azimuth, blade tilt and thrust.
    The local +Y axis runs along the grip. At the damage tick its azimuth is
    almost zero and its pitch is roughly pi/2. Keep the return stroke wound
    through the gap between the two beats."""
    stage=f.phase01
    a=f.action
    player=a in ('light','heavy')
    pattern=('slam' if a=='heavy' else 'cut') if player else f.pattern
    vow=getattr(f,'duel',None)
    if vow and vow.spell:
        # These are commands rather than swings. The lamp, the planets or
        # the hammer moves first. The other hand conducts the response.
        charge=_cease(stage/.71) if a=='windup' else 1.-_cease(stage) if a=='recover' else 1.
        sweep=.0 if a=='windup' else 1. if a=='recover' else _cease(stage/.32)
        if vow.role==REGENT:
            return charge,sweep,charge*(.368-.483*sweep),.482-.599*sweep,.193+1.365*sweep,1.
        if vow.role==EATER:
            return charge,sweep,charge*(-.667+.742*sweep),1.34-.21*sweep,.557+.535*sweep,.0
        return charge,sweep,charge*(.627-1.184*sweep),.123-.376*sweep,-.784+3.25*sweep,.0
    back=(a=='light' and f.combo==2) or (pattern=='double' and f.beat==1)
    hand=-1. if back else 1.
    if player:
        heavy=a=='heavy'
        hit=.53 if heavy else .40
        span=.353 if heavy else .433
        weight=_cease(stage/(hit-.36*span))*(1.-_cease((stage-hit-.32*span)/(1.-hit-.32*span)))
        sweep=_cease(.5+(stage-hit)/span)
    else:
        weight=_cease(stage) if a=='windup' else (1.-_cease(stage)) if a=='recover' else 1.
        if a=='windup' and back:weight=1.
        sweep=.0 if a=='windup' else 1. if a=='recover' else _cease(.5+(stage-.32)/.568)
    if pattern=='thrust':
        # The feet lunge for 1.18 m through the first 32 percent of attack.
        extend=(_cease(stage/.32)*(1.-.671*_cease((stage-.32)/.68)) if a=='attack'
                else .329 if a=='recover' else .0)
        return weight,extend,weight*(.79-1.35*extend),-.248+.043*extend,1.392+.216*extend,1.
    if pattern=='slam':
        # Raise past vertical, accelerate through the tell and carry the blow
        # into a low follow-through. Both halves meet at the active frame.
        if player:
            pitch=-.637+3.094*sweep+2.784*sweep*(1.-sweep)
        else:
            # The mace has already reached the flagstones at the active
            # frame. Aftershocks lift it slightly before the recovery.
            if a=='attack':sweep=_cease(stage/.32)
            pitch=-.637+3.127*sweep
            if a=='attack' and stage>.32:
                pitch-=.223*math.sin(math.pi*(stage-.32)/.68)**2
        return weight,sweep,weight*(.421-1.018*sweep),.117-.483*sweep,pitch,.0
    arc=(1.791-3.582*sweep)*hand
    pitch=1.115+.784*sweep if hand>0. else 1.899-.784*sweep
    return weight,sweep,weight*arc,arc-.132,pitch,.0


def _boot_plane(g,loc,basis,y,size,shoe,rim=None):
    """Fit the sole to the current face of a floor. Each rig has a different
    heel, toe and tread. Ignore missing floors across a gap or next storey."""
    x,z=loc[0],loc[2]
    floor=g.floor
    limit=y+.471*size
    h=floor(x,z,limit)
    if abs(h-y)>.472*size:h=y
    def probe(x,z):
        sample=floor(x,z,limit)
        return (sample-h)/size if abs(sample-y)<.472*size else .0
    # Coordinates relative to the ankle in the boot's yaw frame. Use the
    # actual support hulls, brought just inside the bevel on the toe cap.
    heel,toe,width=shoe
    right_x,right_z=width*size*basis[0,0],width*size*basis[2,0]
    fx,fz=size*basis[0,2],size*basis[2,2]
    back_x,back_z=x+heel*fx,z+heel*fz
    front_x,front_z=x+toe*fx,z+toe*fz
    bl=probe(back_x-right_x,back_z-right_z)
    br=probe(back_x+right_x,back_z+right_z)
    fl=probe(front_x-right_x,front_z-right_z)
    fr=probe(front_x+right_x,front_z+right_z)
    slope=max(-.61,min(.61,.5*(fl+fr-bl-br)/(toe-heel)))
    cross=max(-.51,min(.51,.25*(fr+br-bl-fl)/width))
    pitch=-math.atan(slope)
    roll=math.atan(cross*math.cos(pitch))
    tangent=_cx(pitch)@_cz(roll)
    # The four probes set the angle. If the heel and toe straddle two
    # different faces, solve the final lift against the rotated leather
    # outline instead of a rectangular corner that is not on the boot.
    warp=max(abs(bl+fr-br-fl),abs(.5*(fl+fr)-toe*slope),abs(.5*(bl+br)-heel*slope))
    if rim is not None and warp>.0009:
        contact=rim@(basis@tangent).T
        lift=max(probe(x+u*size,z+w*size)-v for u,v,w in contact.tolist())
        return tangent,min(.301,max(-.249,(h-y)/size+lift-.106))
    # A crowned step can touch one corner before it touches the centre.
    edge=max(bl+width*cross-heel*slope,br-width*cross-heel*slope,
             fl+width*cross-toe*slope,fr-width*cross-toe*slope)
    if size>1.19 or abs(fl+br-fr-bl)>.004:
        # A diagonal ridge between two terrain triangles can cross the arch
        # without reaching the corners, especially under the largest sabatons.
        mid=.5*(heel+toe)
        for t in (mid,(mid+toe)*.5):
            mx,mz=x+t*fx,z+t*fz
            edge=max(edge,probe(mx-right_x,mz-right_z)+width*cross-t*slope,
                     probe(mx+right_x,mz+right_z)-width*cross-t*slope,
                     probe(mx,mz)-t*slope)
    shift=(h-y)/size+.106*(math.sqrt(1.+slope*slope+cross*cross)-1.)
    return tangent,min(.301,max(-.249,shift+min(.072,max(.0,edge))))


def _charge(f,height,g,shoe,fall,climb,seat,phase,speed,gait,run,ux,uz,attack,sweep,
            fold,hip,lower,frame,root,brace,heavy_arm,breadth,reach,jumping,rims=None):
    """Ankles in local metres. Lower the hips on a slope before solving
    either knee so both greaves can reach the boots at the same time."""
    anchors=[]
    walking=not (fold or fall or climb or seat or jumping)
    pelvis=hip[1]
    if seat:body,bend=_saddle(g)
    for i,sign in enumerate((-1.,1.)):
        femur=lower@np.array(((.105+.031*heavy_arm)*sign*breadth,.001,0.))
        lead,up,tip=_footprint((phase+.5*i)%1.,speed,gait,run)
        x=(.131+.126*brace+.072*heavy_arm+.064*attack)*sign+ux*lead
        z=(.105*(1.-gait)+.104*heavy_arm*(1.-gait))*sign+uz*lead
        z+=(sweep-.35)*attack*sign*.281
        ankle=np.array((x,.106-hip[1]+(.16+.267*run)*up+.083*abs(tip),z))
        if climb:
            ankle=np.array((.163*sign,-.708+.193*lead*2.93,.199+.114*up))
        elif jumping:
            tuck=max(.0,1.-abs(getattr(g,'vy',.0))/7.43)
            ankle=np.array((sign*.194,-.867+(.334+.122*sign)*tuck,
                            (.229*sign-.213)*(.381+.619*tuck)))
            tip=.31-.3*sign
        elif fold:
            ankle=(1.-fold)*ankle+fold*np.array((.183*sign,-.327-.08*sign,.117+.109*sign))
            tip=.95*fold
        elif fall:
            ankle=(1.-fall)*ankle+fall*np.array((.184*sign,-.899,-.072))
        if seat:
            # The irons pivot with the horse, not with the upright rider.
            stirrup=body+bend@np.array((.452*sign,-.239,.158))
            grip=_cease(seat*1.52) if sign<.0 else _cease((seat-.125)/.875)
            ankle=ankle*(1.-grip)+grip*(stirrup-_cy(f.heading).T@hip)
            if sign>.0:
                # Swing the free leg across the cantle before placing it.
                arc=math.sin(math.pi*grip)
                ankle+=np.array((.25,.689,-.577))*arc
            tip*=1.-seat
        sole=_cy(.14*sign+.17*gait*ux)
        if heavy_arm and i==0 and walking and attack and sweep>.17:
            # Pivot the trailing foot on the ball of the sabaton. A flat,
            # fully planted heel would drive the fluted greave through the
            # floor as the knee bends under the hammer's follow-through.
            angle=.159*attack*_cease((sweep-.17)/.83)
            tilt=_cx(angle)
            end=.28
            if rims is not None:
                points=rims[i]
                pivot=points[(points@tilt[1]).argmin()]
                end=float(pivot[2])
                lift=-float(pivot@tilt[1])-.106
            else:lift=end*math.sin(angle)+.106*(math.cos(angle)-1.)
            ankle+=sole@np.array((.0,lift,.106*math.sin(angle)+end*(1.-math.cos(angle))))
            tip+=angle
        if walking:
            if shoe is not None:
                loc=root+height*(hip+frame@ankle)
                tangent,correction=_boot_plane(g,loc,frame@sole,root[1],height,shoe,
                                                rims[i] if rims is not None else None)
                ankle[1]+=correction
                sole=sole@tangent
            lateral=(ankle[0]-femur[0])**2+(ankle[2]-femur[2])**2
            drop=math.sqrt(max(.37,reach**2-lateral))
            pelvis=min(pelvis,hip[1]+ankle[1]+drop-femur[1])
        anchors.append((femur,ankle,sole@_cx(tip)))
    if walking and pelvis<hip[1]:
        for _,p,_ in anchors:p[1]+=hip[1]-pelvis
        hip[1]=pelvis
    return anchors


def _floor_adjust(g,slot,pose,base_y):
    # The support bank was sampled from the very meshes drawn by the host.
    # Transform just the vertical coordinate of each support point. A guide
    # in the standalone fitting room can also run without coast data.
    points=getattr(g,'contacts',None)
    if points is None:
        cutoff=pose[:,1,3].copy()
        cutoff-=np.array((.23,.28,.294,.14,.14,.15,.15,.106,.106,.193,.193,.107,.107,.097,.097,.091,.091))
        return float(base_y-cutoff.min())
    vertical=pose[:,1,:3]
    support=np.einsum('ijk,ik->ij',points[slot],vertical)
    minimum=float((support.min(1)+pose[:,1,3]).min())
    return base_y+.004-minimum


def armature(d,g,f,slot,height=1.,torso_only=False):
    base=560 if slot==10 else 152+slot*24
    thigh,shin,torso,arm,breadth,head=court_build(slot)
    lord=slot in (1,9,10)
    heavy_arm=slot in (9,10)
    iron=slot==9
    eclipse=slot==10
    vow=getattr(f,'duel',None)
    player=f is g
    a=f.action
    if a=='dead' and f.phase01>=1. and not player:return
    clock=g.clock
    stage=f.phase01
    root=np.array((f.x,f.y,f.z))
    climb=player and g.motion and g.motion[0] in ('chain','climb')
    mounted=player and getattr(g,'ride_mix',0.)>.001 and a not in ('dodge','dead','attack','heavy','light')
    seat=_cease((g.ride_mix-.241)/.759) if mounted else .0
    jumping=player and not f.grounded and not g.motion and not mounted
    shield=player and g.defending
    drink=player and a=='drink'
    roll=stage if a=='dodge' else 0.
    hurt=math.sin(math.pi*stage) if a=='hurt' else 0.
    fall=_cease(stage*1.35) if a=='dead' else 0.
    walking=a not in ('dead','hurt','windup','attack','recover','dodge') and not mounted
    phase,speed,ux,uz=_cadence(g,f,height,walking)
    running=min(1.,speed/6.65)
    gait=min(1.,speed*.725)
    stride=math.tau*phase+.28
    if mounted:gait,stride,running=.08*g.canter,g.hooves,.66*g.canter
    if climb:
        gait,stride,speed,running=1.,clock*6.2,2.34,.21
        phase=(stride/math.tau)%1.
    leg_a,leg_b=.423*thigh,.428*shin
    hip_rest=.106+leg_a+leg_b-.027
    hip_lift=hip_rest-(.023+.098*running)*gait-(.023+.036*running)*gait*math.cos(2.*stride-2.12)
    attack=sweep=arc=blade=tilt=thrust=.0
    if a in ('light','heavy','attack','windup','recover'):
        attack,sweep,arc,blade,tilt,thrust=_strike(f)
    slam=a=='heavy' or (not player and getattr(f,'pattern','')=='slam')
    fold=_cease(roll/.274)*(1.-_cease((roll-.662)/.338))
    channel=attack if vow and vow.spell else .0
    # Draw both hands in, then break the old seal. The wound pose ends
    # before the first read of the second phase. Both feet stay planted.
    vowing=math.sin(math.pi*min(1.,vow.age/.917))**2 if vow and vow.raised else .0
    broken=(hurt**.69 if a=='hurt' and vow and f.action_duration>1.02 else .0)
    turn=f.heading
    reverse=False
    if roll:
        delta=math.remainder(getattr(f,'_dodge_yaw',turn)-turn,math.tau)
        reverse=getattr(f,'locked',-1)>=0 and abs(delta)>2.41
        if reverse:delta=math.remainder(delta+math.pi,math.tau)
        turn+=delta*_cease(roll/.21)*(1.-_cease((roll-.78)/.22))
    yaw=_cy(turn)
    revolution=math.tau*_cease((roll-.036)/.856)*(-1. if reverse else 1.)
    flip=_cx(revolution)
    frame=yaw@flip@_cx(-1.47*fall)
    hip=np.array((0.,hip_lift-.45*fold-.705*fall-.083*attack,.053*attack+.05*hurt))
    sway=math.sin(clock*(1.719 if lord else 2.26)+slot)
    coil=(.27 if eclipse else .124 if iron else -.031 if lord else .0)*(1.-.56*attack)
    brace=(.131 if eclipse else .107 if iron else .022 if lord else .0)
    if fold:
        # Curl around the sternum rather than pinning the belt to the
        # movement origin. Roll on the padded left shoulder, not the crown.
        hip-=yaw@np.array((.076*fold,.0,fold*(.089*flip[2,1]+.298*flip[2,2])))
    hip[1]-=.293*broken+.236*vowing
    hip[1]-=.044*shield+brace*(.871+.129*sway)+.138*attack*sweep*slam
    hip+=yaw@np.array((-.036*gait*math.cos(stride)+.039*attack*math.sin(arc),.0,.094*attack*sweep))
    if mounted:
        saddle,bend=_saddle(g)
        position=saddle+bend@np.array((0.,.554,-.074))
        vault=math.sin(math.pi*seat)
        hip+=seat*(yaw@position-hip)+yaw@np.array([-.341*vault,.244*vault,-.036*vault])
    lower=_cy(.129*gait*math.sin(stride)+arc*.17)@_cx(-.31*fold)
    body=_cy(.066*(1.-attack)*math.sin(clock*1.24+slot)+arc*.372-.143*shield-.16*gait*math.sin(stride))@_cx(
        .047+coil+.161*running+.26*shield+1.006*fold-.36*hurt+
        attack*((-.191+.728*sweep) if slam else .189*sweep)+.013*sway)@_cz(
        .052*math.sin(stride)*gait+.041*hurt+.568*fold-.089*ux*gait)
    if vow:
        body=body@_cx(.773*broken+.654*vowing-.174*channel*(1.-sweep))@_cz(
            .213*broken+(-.151 if eclipse else .096)*channel)
    breath=.009*math.sin(clock*2.34+slot)
    spine=np.array((0.,.106+breath-.069*fold,-.043*fold))
    terrain=getattr(g,'outside',False) and hasattr(g,'floor') and (
        player or (g.x-f.x)**2+(g.z-f.z)**2<26.**2)
    shoe=None
    if terrain and not (player and g.motion and g.motion[0]=='kiln'):
        shoes=getattr(g,'treads',None)
        shoe=shoes[slot] if shoes is not None else (-.081,.211,.068)
    rims=getattr(g,'outsoles',None)
    feet=_charge(f,height,g,shoe,fall,climb,seat,phase,speed,gait,running,ux,uz,
                 attack,sweep,fold,hip,lower,frame,root,brace,heavy_arm,breadth,
                 leg_a+leg_b-.003,jumping,rims[slot] if rims is not None else None)
    def joint(k,p,basis):
        q=d[base+k]
        q[:,:3]=frame@basis*height
        if k==0:q[:,:3]*=(breadth,1.089,1.027)
        elif k==1:q[:,:3]*=(breadth,torso,1.039)
        elif k==2:q[:,:3]*=head
        elif 3<=k<=6:q[:,:3]*=(breadth,thigh if k<5 else shin,1.018)
        elif 9<=k<=12:q[:,:3]*=(breadth,arm,1.019)
        elif 17<=k<=20:q[:,:3]*=1.119
        q[:,3]=root+(hip+frame@p)*height
    joint(0,np.zeros(3),lower)
    joint(1,spine,body)
    joint(2,spine+body@np.array((0.,.474*torso,.02)),
          body@_cy(-.3*arc+.07*math.sin(1.46*clock)-.656*fold)@_cx(
          -.09-.161*running+.23*hurt-.15*shield+.915*fold-.19*sweep*attack*slam))
    for i,sign in enumerate((-1,1)):
        femur,ankle,sole=feet[i]
        forward=math.sin(stride)*gait*sign
        pole=np.array((sign*(.141+.541*seat),.0,1.))
        line=ankle-femur
        if line@line>(leg_a+leg_b-.001)**2:
            ankle=femur+_cunit(line)*(leg_a+leg_b-.001)
        knee=_bend(femur,ankle,pole,leg_a,leg_b)
        joint(3+i,femur,_down(femur,knee))
        joint(5+i,knee,_down(knee,ankle))
        if seat:sole=_cx(math.atan2(bend[2,1],bend[1,1])*seat)@sole
        joint(7+i,ankle,sole)
        shoulder=spine+body@np.array((sign*breadth*(.242+.034*lord+.047*heavy_arm),.357*torso,.0))
        if i:
            hand=np.array((.374,-.018+.118*running-.13*forward+.009*sway,.246+.117*running+.163*forward))
            if lord:
                hand=np.array((.52 if heavy_arm else .411,
                               .119 if eclipse else .179 if iron else .318,
                               .421 if not eclipse else .318))
                hand+=np.array((.046*sway,.044*sway-.122*forward,.037*sway+.084*forward))
            if attack:
                rest=hand
                if slam:
                    through=math.sin(math.pi*sweep)
                    hand=np.array((.334-.191*sweep,.947-.827*sweep,
                                   -.179+.732*sweep+.582*through))
                elif thrust:
                    hand=np.array((.427-.214*sweep,.231+.098*sweep,.09+.84*sweep))
                else:
                    # The cross-cut begins where the first stroke finishes.
                    hand=np.array((.227+.462*math.sin(blade+.132),
                                   .313+.199*(1.59-tilt),.366+.472*math.cos(blade*.787)))
                hand=hand*attack+rest*(1.-attack)
            if channel and not iron:
                pose=np.array((.492,.703-.346*sweep,.108+.628*sweep) if not eclipse else
                              (.695,.418-.361*sweep,-.315+.407*sweep))
                hand+=(pose-hand)*channel
            if broken:hand+=(np.array((.43,-.342,.417))-hand)*broken
            if drink:
                sip=math.sin(math.pi*stage)
                hand=np.array((.42-.37*sip,.55*sip,.266))
            if shield:hand=np.array((.341,.321,.481))
        else:
            hand=np.array((-.464-.054*attack,.214+breath+.058*forward,.367-.16*attack+.121*forward))
            if not player:hand+=(-.031,-.196,.027)
            if lord:
                hand=np.array((-.576 if heavy_arm else -.463,
                              .153 if iron else .421 if eclipse else .327,
                              .378 if iron else .546 if eclipse else .423))
                hand+=np.array((-.119*attack,.073*sway+.074*forward-.193*attack,.031*sway-.22*attack))
            if channel:
                if iron:pose=np.array((-.067,.774-.636*sweep,.162+.421*sweep))
                elif eclipse:pose=np.array((-.452,.964-.469*sweep,.297+.461*sweep))
                else:pose=np.array((-.651,.734-.682*sweep,.318+.112*sweep))
                hand+=(pose-hand)*channel
            if broken:hand+=(np.array((-.477,-.362,.18))-hand)*broken
            if shield:hand=np.array((-.38,.389,.528))
        if mounted:
            aim=np.array((.236,.223,.497)) if i else np.array((-.482,.279,.249))
            hand=hand*(1.-seat)+seat*aim
        if roll:hand=hand*(1.-fold)+np.array((sign*.402,.189,.339))*fold
        if climb:hand=np.array((sign*.234,.601+.243*forward,.308))
        hand[0]*=breadth
        hand[1]=hand[1]*torso-.024*(1.-attack)
        hand[2]*=1.047
        line=hand-shoulder
        if line@line>(.647*arm)**2:hand=shoulder+_cunit(line)*(.647*arm)
        elbow=_bend(shoulder,hand,np.array((.55*sign,-.72,-1.)),.327*arm,.326*arm)
        joint(9+i,shoulder,_down(shoulder,elbow))
        joint(11+i,elbow,_down(elbow,hand))
        grip=_down(elbow,hand)
        joint(13+i,hand,grip)
        if i:
            if drink:
                joint(22,hand,_cx(-1.8*sip))
            elif not climb:
                rest=.849 if player else .43
                ang=.27+rest
                high=.762+.191*running+.491*rest+.079*forward
                twist=-rest*.94
                edge=-.107
                if lord:
                    # Different resting balances for the crozier, sledge and sickle.
                    ang=(.918 if eclipse else -.619 if iron else .103)
                    edge=-(.188 if eclipse else .226 if iron else .021)
                    high=(.894 if eclipse else .178 if iron else .057)+.072*sway
                    twist=-ang
                if attack:
                    ang+=(blade-ang)*attack
                    high+=(tilt-high)*attack
                    edge*=1.-attack
                    twist+=(.0 if thrust or slam else -.859)*attack-twist*attack
                if fold:
                    ang+=(1.571-ang)*fold
                    high+=(1.571-high)*fold
                    edge*=1.-fold
                    twist*=1.-fold
                sword=_cy(ang)@_cx(high)@_cz(edge)@_cy(twist)
                contacts=getattr(g,'contacts',None)
                if slam and attack and high>1.913 and contacts is not None:
                    # Pivot round the fist until the outside of this weapon
                    # just clears the floor. A broad sledge, a tapered sword
                    # and the projecting toe of the sickle stop at different
                    # angles. Do not move the hand off the haft.
                    grip_y=hip[1]+float(frame[1]@hand)
                    support=contacts[slot,15]
                    rest_basis=_cz(edge)@_cy(twist)
                    def clips(pitch):
                        return grip_y+float((support@(_cx(pitch)@rest_basis)[1]).min())<.008
                    if clips(high):
                        lo,hi=1.693,high
                        for _ in range(8):
                            mid=(lo+hi)*.5
                            if clips(mid):hi=mid
                            else:lo=mid
                        sword=_cy(ang)@_cx(lo)@rest_basis
                if shield:sword=_cy(-1.297)@_cx(1.079)
                if not mounted:
                    joint(15,hand,sword)
                    joint(13+i,hand,sword)
        else:
            if not player:
                offhand=_cy(-.531)@_cx(-.079)
                if slot==1:
                    offhand=_cx(.167*math.sin(2.61*clock)+.151*gait*math.cos(stride)+.283*attack)@_cz(.117*sway+.16*arc)
                if eclipse:
                    offhand=_cy(.136+.177*math.sin(clock))@_cx(-.383-.131*sway-.283*attack)
                    centre=hand+offhand@np.array([-.084,.104,.249])
                    for j in range(3):
                        joint(21+j,centre,_cz(-1.287+j*1.21)@_cx(.463+j*.37)@_cy(clock*(1.438+.447*j)+j*1.05+4.7*attack))
                joint(16,hand,offhand)
                joint(13+i,hand,offhand)
            else:
                handle=_cz((.192+running*.151)*(1.-fold)+1.571*fold)@_cx((.213+.042*math.cos(4.1*clock))*(1.-fold))
                if not climb:
                    joint(16,hand,handle)
                    joint(13+i,hand,handle)
                    if g.flame>.005:joint(21,hand,handle)
    if fold or fall:
        adjust=_floor_adjust(g,slot,d[base:base+17],root[1])
        hip[1]+=adjust/height
        for k in (0,21):
            section=d[base+k:base+(17 if k==0 else 24)]
            section[:,1,3]+=(np.abs(section[:,1,:3]).sum(1)>.001)*adjust
    if player:
        # The moving chape no longer becomes a prop under the rolling body.
        # Its upper fitting follows the same belt vertex as the tassets.
        anchor=np.array((-.226,.077,.068))
        belt=d[base]
        q=d[base+23]
        pitch=.078*gait*math.cos(stride)+.352*seat+.091*running
        if roll or fall:
            rest=_cy(.129*gait*math.sin(stride)+arc*.17)
            target=.636 if roll else .55
            pitch+=max(target*fold,.559*fall)
            basis=yaw@rest@_cx(pitch)
        else:basis=frame@lower@_cx(pitch)
        q[:,:3]=basis*(breadth,1.089,1.027)
        q[:,3]=belt[:,3]+(belt[:,:3]-q[:,:3])@anchor
        if mounted:
            # Let the blade sit inside the swaying scabbard. The hilt,
            # blade and belt then share the same point of suspension.
            shaft=_cunit(np.array((-.162,-.568,-.985)))
            target=q[:,3]+q[:,:3]@(anchor-shaft*.155)
            blade=d[base+15]
            blade[:,:3]=basis@_cx(-2.094)@_cz(.147)
            blade[:,3]=target
        # The plume is rooted at the bronze ferrule, but the hair can
        # fan out sideways against the ground during a roll.
        comb=d[base+2]
        swivel=np.array((.0,.332,-.053))
        q=d[615]
        q[:,:3]=comb[:,:3]@_cy(.053*math.sin(clock*3.72)+1.785*fold)@_cx(
            -.087*gait*math.cos(2.*stride)+.044*math.sin(clock*4.23)-.511*fold)
        q[:,3]=comb[:,3]+(comb[:,:3]-q[:,:3])@swivel
        pivot=d[base+16,:,3]+d[base+16,:,:3]@np.array((0.,.557,0.))
        if climb:pivot=root+np.array((.0,1.29,.0))
        d[31,0]=*pivot,g.flame
    # Four arc guides drive the continuous cloth and its soft hem.
    seam=spine+body@np.array((0.,.407*torso,-.184-.033*lord))
    for j,l in enumerate((.278,.295,.299,.313)):
        wave=.113*math.sin(clock*4.+1.16*j+slot)+.043*math.sin(8.5*clock+j*.55)
        pitch=.365 if j==0 else .172
        angle=pitch+wave+.053*j+.557*running+.287*attack
        if mounted:angle+=seat*((.191,.901,.72,.441)[j]-.412*running)
        turn=.026*math.sin(clock*2.1-j*.56)+.089*math.sin(stride)*gait+.11*arc*(3-j)*.32
        cloth=_cy(turn+.072*math.sin(clock*1.24+slot))@_cx(angle+.173*eclipse)
        if fold:
            # Trail the hem in world space, even while the shoulders invert.
            # Keep enough fabric off the ground for the moving embroidery.
            altitude=hip[1]+float(frame[1]@seam)
            aim=math.acos(min(1.,max(-.319,(altitude-.174)/((4.-j)*l*1.119))))
            dragged=max(aim,1.33-.207*j+.127*wave)
            drape=angle+(dragged-angle)*_cease(fold*1.481)
            cloth=flip.T@_cy(turn)@_cx(drape)
        joint(17+j,seam,cloth)
        seam=seam+cloth@np.array((0.,-1.119*l,0.))
    if player and d[28,0,3]<1.18:
        d[base:base+24]=0.
        d[615]=0.
        view=_cy(d[28,1,0])@_cx(d[28,1,1])
        eye=d[28,0,:3]
        for j,x,pitch in ((15,.411,.642),(16,-.54,.155)):
            if climb or (j==15 and mounted):continue
            basis=_cx(pitch)
            pos=np.array((x,-.44,.79))
            if j==15:
                if drink:
                    j=22
                    basis=_cx(-1.21*sip)
                    pos+=np.array((-.319,.33,-.337))*sip
                elif shield:
                    basis=_cy(-1.29)@_cx(1.147)
                    pos[1]+=.193
                elif attack:
                    basis=_cy(attack*blade)@_cx(pitch+(tilt-pitch-.33)*attack)
                    pos+=np.array((.257*math.sin(blade)-.199,.263+.22*(.5-sweep),.253*math.cos(blade)))*attack
            pos[1]-=.491*fold+.021*gait*math.cos(stride*2.)
            d[base+j,:,:3]=view@basis
            d[base+j,:,3]=eye+view@pos
        if not climb:
            d[31,0,:3]=d[base+16,:,3]+d[base+16,:,:3]@np.array((0.,.557,0.))
            if g.flame>.005:d[base+21]=d[base+16]


def _surface_view(g):
    # The shoulder rises slightly over grass. A ridge behind the player can
    # lift or shorten the boom, as can the moving bars of the actual gates.
    eye,dist,yaw,tilt=camera(g)
    if not g.first:
        eye[1]+=.504*(1.-.54*g.lock_mix)*min(1.,dist/2.68)
        if dist>1.2:
            seat=.721*getattr(g,'ride_mix',0.)
            start=np.array((g.x,g.y+1.561+seat,g.z))
            for j in range(2,13):
                q=start+(eye-start)*(j/12.)
                y=court_floor(q[0],q[2],g.draw_age>=1.,g.collapse)
                if salt_enclosure(q[0],q[2]) and getattr(g,'coast_live',False):
                    y=max(y,parapet_height(q[0],q[2],max(q[1]+.28,g.y+.09)))
                if tide_near(q[0],q[2]) and getattr(g,'coast_live',False):
                    y=max(y,tide_floor(q[0],q[2],max(q[1]+.18,g.y+.09),g.chapel.angle,g.chapel.hoist))
                clearance=.22+.32*_cease((j-5.)/7.)
                if q[1]<y+clearance:
                    eye[1]+=(y+clearance-q[1])*12./j
            tilt+=math.atan2(max(.0,eye[1]-g.y-seat-1.851-dist*math.sin(tilt)),dist)
        tilt+=min(.108,max(0.,2.2-dist)*.126)
        if g.locked==4 or getattr(g,'coast_live',False) and g.locked==7:
            # Keep the entire raised hammer visible without placing the camera in the floor.
            tilt-=(.164 if g.locked==4 else .107)*g.lock_mix
        if g.motion and g.motion[0]=='kiln':
            # The open slots in the tower are interrupted by solid masonry
            # hoops, spiral stairs and the lip around a 2.18 m hatch. Tuck
            # the lens inside the shaft, with a clear view past the shoulder.
            walk=min(.81,max(.22,.31*math.hypot(g.motion[3][0]-LIGHTHOUSE[0],
                                                g.motion[3][2]-LIGHTHOUSE[2])))
            t=_cease((g.motion[1]-.22*walk)/(walk+.293))
            neck=_cease((g.deck-31.)/3.02)
            lean=.359-.076*neck
            reach=2.868-1.109*neck
            angle=max(-.49,min(.46,g.pitch))
            direction=np.array((math.sin(yaw),.0,math.cos(yaw)))
            side=np.array((math.cos(yaw),.0,-math.sin(yaw)))
            follow=np.array((g.x,g.y+1.31+.231*neck,g.z))
            inside=follow+side*lean-direction*reach*math.cos(angle)+UP_COURT*(reach*math.sin(angle))
            eye=eye*(1.-t)+inside*t
            tilt=tilt*(1.-t)+angle*t
            dist=g.boom=dist*(1.-t)+reach*t
    return eye,dist,yaw,tilt


# Render family is an expedition property, independent of the ranks of
# enemies on the compass. No two neighbouring patrols share a harness.
_COAST_SUIT=(2,3,4,5,1,6,7,10,6,4,5,3,7,4,6,2,4,5,3,4,2,6)
_BELOW_SUIT=(2,7,6,4,9)

def court_cast(g,order):
    families=_COAST_SUIT if g.outside else _BELOW_SUIT
    taken=set()
    slots={}
    # Keep a unique rig for each actor at a seam between districts, including
    # the retreating guards behind a player running between two camps.
    nearest=sorted(order,key=lambda j:(math.hypot(g.x-g.foes[j].x,g.z-g.foes[j].z),j))
    for i in nearest:
        if i>=len(families):continue
        slot=families[i]
        if slot not in taken:
            slots[i]=slot
            taken.add(slot)
    for i in nearest:
        if i in slots:continue
        slot=next(k for k in (2,3,4,5,6,7) if k not in taken)
        taken.add(slot)
        slots[i]=slot
    return slots

def _ironwork_pose(g,set_pose):
    """Cave apparatus uses the existing gameplay clocks. Newly found
    boxes open about their back hinge while earlier finds stay open."""
    for kind,j,x,y,z,h in FIXTURES:
        home=np.array((x,y,z))
        basis=_cy(h)
        if kind=='wheel':
            spin=math.tau*.86*g.anim[j]
            set_pose(j,home+UP_COURT*1.2,basis@_cz(spin))
            set_pose(616+j-1,home+basis@np.array((.402,.712,.105)),
                     basis@_cz(-3.*spin+.19))
        elif kind=='lever':
            set_pose(j,home+UP_COURT*.85,basis@_cx(-1.12*g.anim[j]))
        elif kind=='gate':
            travel=4.26*g.anim[j]
            for t,s in enumerate((-1.,1.)):
                set_pose(624+t*5+j-5,home+basis@np.array((s*1.479,4.349,.0)),
                         basis@_cz(s*travel/.255))
        elif kind=='cache':
            opened=j in g.found
            release=getattr(g,'cache_release',{}).get(j,-99.)
            # Time is not serialised. An already collected chest must not
            # replay its opening the next time the chamber is entered.
            u=_cease((g.clock-release)/.56) if opened and g.clock>=release else float(opened)
            set_pose(j,home+basis@np.array((.0,.363,.239)),basis@_cx(u*1.701))
            if not opened:
                offset=np.array((.0,.886+.041*math.sin(g.clock*3.14+j),.0))
                set_pose(621+j-13,home+offset,basis@_cy(g.clock*1.347))


UP_COURT=np.array((.0,1.,.0))


def court_palette(g,portrait_cast=None):
    """Shared column-major game packet. 640 rows of 3 RGBA32F texels each.

    Rigid joint rows contain 3x4 matrices. Row 28 is the eye, aim and feet.
    143 selects the rendering zone. 520:539 are the HUD and map readout.
    """
    portrait=getattr(g,'portrait',None)
    if portrait is not None:return portrait.compose(g)
    d=np.zeros((640,3,4),dtype='f')
    C=g.clock
    def set_pose(k,pos,rot=None):
        d[k,:,:3]=np.eye(3) if rot is None else rot
        d[k,:,3]=pos
    if g.outside:
        eye,dist,yaw,tilt=_surface_view(g)
        d[28,0]=*eye,dist
        d[28,1]=yaw,tilt,g.heading,C
        d[28,2]=g.x,g.y,g.z,g.focus or 0
        for j,(i,t,_,_) in enumerate(BELL_SWINGS):
            x,y,z=across_span(i,t)
            a,b,_=SPANS[i]
            rot=_cy(math.atan2(b[0]-a[0],b[2]-a[2]))@_cz(bell_arc(j,g.bell_time))
            pivot=np.array((x,y+4.95,z))
            set_pose(36+j,pivot,rot)
            lag=bell_arc(j,g.bell_time-.12)-bell_arc(j,g.bell_time)
            set_pose((619,637,638,639)[j],pivot+rot@np.array((.0,-4.68+1.5*.59,.0)),rot@_cz(lag))
        dt=max(0.,g.collapse-.64)
        if dt<1.14:
            x,y,z=across_span(4,sum(NORTH_CHASM)/2.)
            set_pose(40,(x,y-13.*dt*dt+.022*max(.0,g.collapse)*math.sin(58.*C),z),_cx(-math.atan2(5.,22.))@_cz(2.*dt))
        tilt=1.488*(1.-_cease(g.draw_age))
        for j,s in enumerate((1.,-1.)):
            set_pose(41+j,across_span(5,.311 if j==0 else .689),_cy(j*math.pi)@_cx(-tilt+s*math.atan2(1.,65.)))
        set_pose(43,(.0,62.1+6.72*_cease(g.grille),126.))
        set_pose(44,(.0,79.8+7.12*_cease(g.rise),198.))
        for i,pt in enumerate(HIGHLAND_SEALS):
            lit=g.brand&(1<<i)
            if lit:set_pose(45+i,pt)
            advance=C*(.154 if not i else -.117) if lit else .0
            set_pose(635+i,np.asarray(pt)+(.0,1.837,.112),_cz(advance))
        if not g.pilgrim:
            set_pose(51,PILGRIM_CHARM)
        else:set_pose(53,(4.72,79.76,193.63))
        angle=_cease(g.draw_age)*math.tau
        set_pose(52,np.array(HIGHLAND_WINCH)+[.0,1.14,.538],_cz(angle))
        set_pose(618,np.array(HIGHLAND_WINCH)+[-.611,1.14,.0],_cz(-2.*angle+math.pi/12.))
        for j in range(6):
            angle=C*(.072+.012*j)+j*1.57
            set_pose(510+j,(math.sin(angle)*1.55,.673*math.sin(3.82*angle),math.cos(angle)*1.61))
    else:
        d[:144]=transforms(g,np.zeros((56,3,4),dtype='f'))
        _ironwork_pose(g,set_pose)
        # Cast housing turns about its yoke. The clapper swings on its own pin.
        p=np.array((.0,-31.68+1.5*.94,-36.77))
        swing=d[125,:,:3]
        t=g.ringing-.43
        lag=-.359*math.sin(11.4*t)*math.exp(-1.53*t) if t>=0. else -.019*math.sin(2.*C)
        set_pose(634,swing@p+d[125,:,3],swing@_cx(lag))
        for i,(x,y,z) in enumerate(JET_SITES):
            active,wait=jet_state(i,C)
            if active:set_pose(503+i,(9.42 if not i else -9.42,y+.74,z),_cy(math.pi if not i else 0.))
            elif wait<1.15:set_pose(505+i,(x,y+.036,z))
    d[143,0]=float(g.outside),(83.4 if g.outside else 88.6)+3.46*g.lock_mix+min(2.2,max(0.,g.speed-4.6)),.0,.0
    if g.lost_ash:set_pose(501,g.lost_ash[:3],_cy(C))
    if g.wave>=0.:
        r=max(.12,(g.wave-(.29 if g.outside else .32))*(6.2 if g.outside else 5.5))
        x,z=g.impact
        y=heath_height(x,z) if g.outside else -32.75
        set_pose(500,(x,y+.137,z),np.diag((r,max(.56,r*.52),r)))
        d[143,1]=x,y+.46,z,max(.0,137.*(1.-g.wave))
    if g.action=='hurt':
        # Very short positional jolt. Does not alter the direction of the next input.
        d[28,0,1]+=.059*math.sin(74.*C)*g.flash
    if g.motion and g.motion[0] in ('climb','chain'):
        g.heading=math.atan2(g.motion[4][0]-g.motion[3][0],g.motion[4][2]-g.motion[3][2])
    if portrait_cast is not None:
        # Make an intact frozen rig even when the previous gameplay camera
        # was in first person, or had retracted inside a wall.
        d[28,0,3]=max(1.21,d[28,0,3])
    armature(d,g,g,0)
    if math.hypot(g.x-g.guide.x,g.z-g.guide.z)<35. and abs(g.y-g.guide.y)<10.:
        armature(d,g,g.guide,8,court_scale(8))
        if portrait_cast is not None:portrait_cast.append((g.guide,8))
    flare=None
    order=list(range(len(g.foes)))
    if len(order)>7:
        # Stable nearest six plus the active boss. The target's HUD slot is
        # remapped below. Never write an eighth fighter over the journey data.
        rank=lambda k:math.hypot(g.foes[k].x-g.x,g.foes[k].z-g.z)
        duel=7 if rank(7)<rank(4) else 4
        key=lambda i:(0 if i==g.locked else 1,rank(i),i)
        pool=sorted((i for i in order if i not in (4,7)),key=key)[:6]
        slots={i:i for i in pool if i<7}
        free=iter(sorted(set((0,1,2,3,5,6))-set(slots)))
        for i in pool:
            if i not in slots:slots[i]=next(free)
        slots[duel]=4
        order=sorted(slots,key=slots.get)
    cast=court_cast(g,order)
    for i,index in enumerate(order):
        f=g.foes[index]
        slot=cast[index]
        scale=court_scale(slot)
        d[524+i,0]=f.x,f.y,f.z,f.hp/f.max_hp
        d[524+i,1]=f.flash,f.phase01,f.action=='windup',f.action=='attack'
        d[524+i,2]=f.alive,f.action in ('chase','attack','windup','recover','hurt'),scale*1.125,f.armored
        if math.hypot(g.x-f.x,g.z-f.z)>79. or abs(g.y-f.y)>26.:continue
        armature(d,g,f,slot,scale)
        if portrait_cast is not None and f.alive:portrait_cast.append((f,slot))
        if f.flash>.069 and (not flare or f.flash>flare[0]):flare=(f.flash,f)
    if flare is not None:
        power,f=flare
        pos=(f.x+(g.x-f.x)*.205,f.y+1.17,f.z+(g.z-f.z)*.205)
        set_pose(502,pos,_cy(3.*C)@_cx(1.21)*power)
        d[143,1]=*pos,24.*power
    if g.parry>.47 or g.heal_flash>.12:
        d[143,1]=g.x,g.y+1.41,g.z,12.*max(g.parry,g.heal_flash)
    d[520,0]=g.hp/g.max_hp,g.stamina/g.max_stamina,g.flash,g.alive
    d[520,1]=(order.index(g.locked)+1 if g.locked in order else 0),g.defending,g.parry,g.counter
    d[520,2]=g.charges,g.ashes,g.bond,g.heal_flash
    d[521,0]=C,g.region,g.prompt,g.notice if g.toast>0 else 0.
    d[521,1]=g.lit,g.gesture,g.ignite,g.flame
    d[521,2]=g.x,g.z,g.yaw,g.y
    d[522,0]=g.brand,g.pilgrim,g.winch,g.hush
    d[522,1]=g.map_open,g.won,g.outside,g.talk
    d[522,2]=g.hand_bell+1,g.sign_time,g.wake,g.tired
    d[523,0]=g.west,g.east,g.short_w,g.short_e
    d[523,1]=g.link,g.treasure,g.camp,g.door
    d[523,2]=g.ringing,g.stagger/3.2,g.last_vent+1,len(g.found)
    d[531,0]=g.travel,g.pilgrim_steps,g.spark_wait,g.relics
    d[531,1]=g.mouse_active,g.first,g.rested,g.hush_index+1
    d[531,2]=g.ashes,g.kills,g.deaths,g.falls
    if g.lost_ash:d[532,0]=g.lost_ash
    d[532,1]=*g.spawn,g.focus or 0
    d[532,2]=g.boss.alive,g.boss.hp/g.boss.max_hp,g.charges,g.collapse
    d[533,0]=g.guide.x,g.guide.y,g.guide.z,g.guide.heading
    d[535,0]=court_cue(g),g.toast,g.wave,g.lock_mix
    d[535,1]=g.draw_age,g.grille,g.rise,g.in_foundry
    d[535,2]=g.fracture[0],g.fracture[1],g.reinforced,g.bell_hits
    d[536,0]=*PILGRIM_CHARM,0
    d[536,1]=*HIGHLAND_SEALS[0],0
    d[536,2]=*HIGHLAND_SEALS[1],0
    d[537,0]=g.motion is not None,g.foes[2].alive,g.speed,g.grounded
    d[537,1]=getattr(g,'restart_meter',.0),bool(getattr(g,'record_error','')),0.,0.
    if g.outside and getattr(g,'coast_live',False):
        show_expedition(g,d,set_pose)
        show_tidehall(g,d,set_pose)
        d[539,0,2]=order[4]==7
    if hasattr(g,'coast_live'):
        trail_pose(g,d,set_pose)
        show_vows(g,d,set_pose,portrait_cast is not None)
    return d

def court_cue(g):
    """One contextual line, shared by the doorway, combat and contraptions."""
    if not g.alive or g.won or g.map_open or g.talk or g.motion:return 0
    if getattr(g,'duelling',None) is not None:
        actor=g.duelling
        cue=actor.duel.cue(actor)
        if cue:return cue
        if g.counter>0.:return 5
        if not g.outside and not g.lit:return (1,2,3,1)[int(g.gesture)]
        if actor.duel.active:return 0
    if g.wave>=0. and g.wave<1.45:return 6
    if g.counter>0.:return 5
    if g.tired>.1:return 17
    if not g.outside:
        if not g.lit:return (1,2,3,1)[int(g.gesture)]
        if g.ignite>.01:return 4
        if g.ringing>=0:return 30
        if g.in_foundry:
            if g.relics&1 and any(.0<=s<.59 for s in g.fracture):return 7
            i=g.last_vent
            if i>=0:
                active,wait=jet_state(i,g.clock)
                if active:return 8
                if g.relics&8:return 9 if wait<1.06 else 10
                if i and g.relics&4:return 11
            if g.region==14 and g.y> -16.5:return 12
            if g.region==17 and not g.link:return 19
            if g.region==17 and not g.boss.alive:return 20
        return 0
    if getattr(g,'coast_live',False) and g.wild:
        if g.locked>=0:return 28 if g.kills==0 else 0
        local=g.chapel.cue(g)
        if local:return local
        if g.focus in (320,321):return 38
        if g.focus==324 and not g.lit:return 39
        if g.focus==326:return 40
        if g.focus==364:return 46
        if salt_enclosure(g.x,g.z) and g.focus is None:
            if g.y>83. and abs(g.z+592.)<3.2 and -39.<g.x< -15.:return 47
            if g.y>81. and g.x>15. and g.z< -577. and not g.salt_open:return 48
            if g.y<69. and not g.salt_open and math.hypot(g.x+21.,g.z+566.)<23.:return 49
            if g.y>82. and g.salt_open and g.x<28. and g.x>-7.:return 50
        if g.focus==331 and not g.lit:return 39
        if g.echo_left>0. or g.echo_right>0.:return 41
        if g.focus is not None:return 0
        if not g.mouse_active and g.clock<9.:return 21
        if g.mount and g.clock<22.:return 37
        if g.region==26 and not g.mount:return 36
        if math.hypot(g.x-LIGHTHOUSE[0],g.z-LIGHTHOUSE[2])<17. and not g.brand&2:return 42
        if g.region==29 and not g.brand&1 and math.hypot(g.x-VESPERS[0],g.z-VESPERS[2])<26.:return 43
        if g.brand==3 and g.sign_time<5.:return 44
        if g.region==31 and g.lens!=3 and math.hypot(g.x-ARMILLARY[0],g.z-ARMILLARY[2])<18.:return 45
        return 0
    if 0.<=g.collapse<.84:return 16
    if g.hand_bell>=0:
        if g.hush>0.:return 15
        if g.spark_wait>0.:return 29
        return 14
    if -40.<g.x< -34. and 70.4<g.z<82.7:return 13
    if g.locked>=0:return 28 if g.kills==0 else 0
    if g.focus in (200,201,202,203) and g.bond<3 and g.ashes<3:return 18
    if g.focus is not None:return 0
    if g.region==18:
        if g.z>22. and g.foes[0].alive:return 22
        if not g.mouse_active and g.clock<28.:return 21
        if g.clock<13.:return 26
    if abs(g.x)<11. and 44.<g.z<54. and not g.brand:return 25
    if g.region==20 and not g.brand&1 and g.z>96.:return 23
    if g.region==21 and not g.brand&2 and not g.foes[2].alive:return 34
    if g.region==22 and g.brand==3 and g.z<123.:return 24
    if not g.boss.alive and g.pilgrim and g.region==25:return 33
    return 0

def show_expedition(g,d,set_pose):
    clock=g.clock
    # The entire shore shares one astronomical clock. Ring down, don't animate
    # a silhouette. The clapper is suspended at an actual world-space pivot.
    for j,(x,y,z) in enumerate(ORACLES):
        remaining=(g.bell_left,g.bell_right)[j]
        swing=.68*math.sin((2.61-remaining)*(5.8+.53*j))*(remaining/2.61)**1.41
        pivot=np.array((x,y+4.69,z))
        yoke=_cz(swing)
        set_pose(425+j,pivot,yoke)
        # The eye follows the casting, then the free clapper lags, reverses
        # and strikes the opposite wall. The rope is attached to its lower ring.
        delay=(2.61-remaining)*(8.69+.437*j)
        loose=.455*math.sin(delay)*(remaining/2.61)**1.13
        r=.811 if j else 1.01
        set_pose(606+j,pivot+yoke@np.array((.0,-1.98+1.5*r,.0)),yoke@_cz(loose))
        if (g.brand&1) or (g.echo_left,g.echo_right)[j]>0.:set_pose(427+j,(x,y,z))
    set_pose(429,(LIGHTHOUSE[0],LIGHTHOUSE[1]+g.deck,LIGHTHOUSE[2]))
    origin=np.array(LIGHTHOUSE)
    for j in range(4):
        a=(j+.5)*math.pi*.5
        mat=_cy(a)
        rope_y=g.deck+1.516
        set_pose(594+j,origin+mat@np.array((.0,rope_y,2.)),mat@np.diag((1.,43.72-rope_y,1.)))
        set_pose(598+j,origin+mat@np.array((.0,43.742,2.479)),
                 mat@_cy(math.pi*.5)@_cz(g.deck/.482))
        set_pose(602+j,origin+mat@np.array((.0,40.593-.953*g.deck,3.773)),mat)
    for j,sign in enumerate((-1.,1.)):
        # The moving rider, helmet and light have to clear the hatch
        # together. An empty platform still keeps the landing safe to summon.
        aboard=g.motion and g.motion[0]=='kiln'
        opening=_cease((g.deck-31.61)/3.72) if aboard else _cease((g.deck-38.56)/.413)
        set_pose(460+j,(LIGHTHOUSE[0]+sign*opening*2.27,LIGHTHOUSE[1]+LIFT_TOP-.017-.25*opening,LIGHTHOUSE[2]))
    if g.brand&2:set_pose(430,WATCH_FIRE)
    u=_cease(getattr(g,'brake_turn',float(g.wind_song)))
    turn=4.893*u
    # Ore tub and sling swing together about the fixed sheave.
    set_pose(614,np.asarray(QUARRY)+(3.7,11.41,-4.39),
             _cx(.047*math.sin(clock*1.07))@_cz(.039*math.sin(clock*.917+1.4)))
    home=np.asarray(WIND_BRAKE)
    set_pose(608,home+(.0,1.38,-.539),_cz(turn))
    set_pose(609,home+(-.646,1.38,.736),_cz(-2.2*turn+math.pi/10.))
    lower=home+(-1.484,3.537-turn*.177,1.035)
    set_pose(610,lower)
    set_pose(611,lower,np.diag((1.,.179+turn*.177,1.)))
    set_pose(431,(WINDMILL[0],WINDMILL[1]+13.5,WINDMILL[2]-6.317),_cz(g.chain_age))
    # The fork carries the second hinge around the first and the third follows
    # both of them. Swinging the first ring cannot tear the next one loose.
    axis=ARMILLARY[0],ARMILLARY[1]+19.2,ARMILLARY[2]
    t=getattr(g,'sphere_clock',clock)
    frame=_cx(.733+.119*t)
    set_pose(432,axis,frame)
    frame=frame@_cz(1.013-.216*t)
    set_pose(433,axis,frame)
    set_pose(434,axis,frame@_cx(1.476+.333*t))
    for j,p in enumerate((VESPERS,LIGHTHOUSE)):
        v=math.atan2(p[0]-ARMILLARY[0],p[2]-ARMILLARY[2])
        point=(ARMILLARY[0]+6.1*math.sin(v),ARMILLARY[1]+2.54,ARMILLARY[2]+6.1*math.cos(v))
        locked=bool(g.lens&(1<<j))
        value=getattr(g,'sight_turn',(.0,.0))[j]
        phase=1.-_cease(value)
        set_pose(612+j,point,_cy(v)@_cz((.91+j*.497+.093*math.sin(clock*.729))*phase))
        if locked:set_pose(435+j,point,_cy(v))
    if g.star.alive:
        set_pose(437,(STARFALL[0],STARFALL[1]+12.94+.61*math.sin(clock*.51),STARFALL[2]+12.),
                 _cy(clock*.29)@_cz(clock*.17))
    for i,p in enumerate(HEARTHS):
        if g.kindled&(1<<i):set_pose(441+i,p,_cy(.57*clock))
    for j,(x,y,z) in enumerate(RELIC_SITES):
        if not g.recovered&(1<<j) and (j!=1 or g.lit) and (j!=6 or not g.star.alive):
            set_pose(451+j,(x,y+1.882+.064*math.sin(clock*2.11+j),z),_cy(clock*.711+j*.79))
    k=_cease(g.salt_age)
    x,y,z=SALT_LENS
    p=(x,y+2.88,z-1.69)
    orientation=_cx((1.-k)*1.233)@_cz(k*math.pi*.75)
    set_pose(462,p,orientation)
    x,y,z=SALT_DOOR
    set_pose(463,(x,y+4.46*_cease((g.salt_age-.14)/.86),z))
    if g.salt_open:
        set_pose(464,p,orientation)
        left=[(math.hypot(x-g.x,z-g.z),j) for j,(x,_,z) in enumerate(RELIC_SITES) if not g.recovered&(1<<j)]
        if left and g.wild:d[554,0]=*RELIC_SITES[min(left)[1]],1.
    d[554,1]=*SALT_LENS,g.salt_open
    court_ravens(g,set_pose)
    d[538,0]=1.,g.wild,g.atlas,g.recall_id
    d[538,1]=g.kindled,g.seen_sites,g.lens,g.mount
    d[538,2]=g.echo_left,g.echo_right,g.wind_song,g.combat_hold
    d[539,0]=g.recovered,g.ride_mix,0.,g.hearth
    d[553,1]=*VESPERS,g.star.alive
    d[539,1]=*ARMILLARY,0.
    d[539,2]=*LIGHTHOUSE,g.deck
    if g.wild:
        d[536,1]=*VESPERS,0.
        d[536,2]=*LIGHTHOUSE,0.
    for j,p in enumerate(HEARTHS+HIGHLAND_CAMPS):
        d[540+j,0]=*p,float(bool(g.kindled&(1<<j)))
    for j,p in enumerate(COAST_NODES):
        d[540+j,1]=*p,float(bool(g.seen_sites&(1<<j)))
    for j,p in enumerate(RELIC_SITES):
        d[540+j,2]=*p,float(bool(g.recovered&(1<<j)))
    if g.echo_left>0. or g.echo_right>0.:
        d[553,0]=*ORACLES[1 if g.echo_left>0. else 0],1.
    if g.ride_mix>.0 and d[28,0,3]>1.17:
        mount_pose(g,d,set_pose)

def horse_bob(g):
    gallop=_cease((g.canter-.58)*2.67)
    step=.037*math.cos(2.*g.hooves+.217)
    bound=.061*math.cos(g.hooves+.79)+.029*math.cos(2.*g.hooves+1.06)
    return .047+.007*math.sin(2.19*g.clock)+g.canter*(step+(bound-step)*gallop)

def _saddle(g):
    h=g.heading
    root=np.array((g.x,g.y,g.z))
    yaw=_cy(h)
    def ground(p):
        q=root+yaw@p
        return max(-.39,min(.39,heath_height(q[0],q[2])-g.y)) if g.grounded else 0.
    heave=horse_bob(g)
    front=ground(np.array((.0,.0,.788)))
    rear=ground(np.array((.0,.0,-.751)))
    grade=math.atan((rear-front)/1.54)
    rise=.071*g.canter*math.sin(g.hooves+.67) if g.grounded else -.145*max(-1.,min(1.,g.vy*.207))
    bend=_cx(.68*grade+rise)
    f=_cease(g.ride_mix)
    lead=1.-_cease((g.ride_mix-.09)/.683)
    # Arrive at a canter from the rider's right. Saddle, feet and bit all
    # travel the same path, at full scale, including on dismount.
    return np.array((1.024*lead,1.249+heave,-2.318*lead**2)),bend


# Bind-space low points on the steel rim. The open ends face back.
_HOOF_RIM=np.array([(sign*x,y,z) for sign in (-1.,1.)
                    for x,y,z in ((.00488,-.111,.13689),(.05688,-.11131,.10557),
                                  (.07898,-.11197,.03667),(.07045,-.11245,-.01252),
                                  (.04504,-.11282,-.05054))])


def mount_pose(g,d,set_pose):
    # World-up springs at the four contact points. The moving trot is driven
    # by distance and the swing-to-stance transition by a diagonal pair cycle.
    f=_cease(g.ride_mix)
    if f<.016:return
    root=np.array((g.x,g.y,g.z))
    yaw=_cy(g.heading)
    def ground(p):
        q=root+yaw@p
        return max(-.53,min(.607,heath_height(q[0],q[2])-g.y))
    body,bend=_saddle(g)
    def apply(row,point,rot):
        set_pose(row,root+yaw@point,yaw@rot)
    apply(392,body,bend)
    curl=.045*math.sin(g.clock*2.66)+g.canter*(.117+.096*math.sin(g.hooves+.6))
    neck=body+bend@np.array((.0,.148,.481))
    neck_basis=bend@_cy(.074*math.sin(g.clock*1.63))@_cx(curl)
    apply(393,neck,neck_basis)
    poll=neck+neck_basis@np.array((.0,.592,.496))
    head_basis=neck_basis@_cx(-.081-.042*math.sin(g.clock*2.67)+.143*g.canter)
    apply(394,poll,head_basis)
    tail=body+bend@np.array((.0,.192,-.944))
    t0=bend@_cz(.157*math.sin(4.66*g.clock))@_cx(.329+.51*g.canter)
    t1=t0@_cz(.201*math.sin(g.clock*4.52-.71))@_cx(-.218+.146*math.cos(g.hooves-.6))
    apply(395,tail,t0)
    apply(396,tail+t0@np.array((0.,-.49,0.)),t1)
    def segment(j,a,b,length):
        v=_down(a,b)
        v[:,1]*=math.sqrt(float((a-b)@(a-b)))/length
        apply(j,a,v)
    arrive=1.-_cease(g.ride_mix/.763)
    effort=max(arrive,min(1.,g.canter*1.8))
    gallop=_cease((g.canter-.356)*2.39)
    # A planted hoof sweeps back in the saddle frame at the ground speed.
    # Shorten the support phase at speed, instead of stretching a leg by
    # half its length. The clock is identical to the one in Pilgrimage.step.
    speed=max(6.8*arrive,min(19.32,g.speed))
    rate=(7.6+.451*min(speed,18.))*min(1.,speed*.428)
    cycle=math.tau*speed/max(1.e-6,rate)
    # Keep the stance short on inclines. In particular, the downhill
    # diagonal should not hang off a steep slope at its normal full reach.
    clearance=.0 if g.grounded else max(.0,g.y-heath_height(g.x,g.z))
    land=1.-_cease(clearance/.516)
    reach=.49+.124*gallop
    if land:
        across=ground(body+(.41,.0,.0))-ground(body+(-.41,.0,.0))
        along=ground(body+(.0,.0,.71))-ground(body+(.0,.0,-.71))
        incline=math.hypot(across/.82,along/1.42)
        reach*=1.-.358*land*_cease((incline-.079)/.319)
    stance=min(.473,2.*reach/max(.1,cycle))
    length=.5*cycle*stance*min(1.,max(arrive,g.canter)*6.1)
    # A leap gathers the forelegs first. The hind legs trail the saddle,
    # then sweep underneath it before the front shoes meet the ground.
    flight=.0
    if not g.grounded:
        # Follow actual clearance over rising ground and after small drops.
        # On a long descent the legs open for landing and stay extended.
        flight=_cease((7.38-g.vy)/2.48)*_cease(clearance/(.589+.123*max(.0,-g.vy)))
    passage=_cease((7.33-g.vy)/14.66)
    for j in range(4):
        left=-1. if j%2==0 else 1.
        fore=j<2
        side=1. if fore else -1.
        axle=.526 if fore else -.623
        attach=body+bend@np.array((.199*left,-.016,axle))
        phase=(g.hooves-arrive*5.456)/math.tau+(.0,.5,.5,.0)[j]
        t=(phase+gallop*(.0,.357,-.127,.227)[j])%1.
        if t<=stance:
            step=1.-2.*t/stance
            up=.0
            fold=.0
        else:
            a=(t-stance)/(1.-stance)
            # Lift at the heel, bring the hoof through below the chest
            # and straighten the carpus as the forefoot reaches forward.
            step=-math.cos(a*math.pi)
            up=math.sin(math.pi*a)
            fold=up*(1.+.238*math.sin(math.tau*a))
        lift=effort*up*(.218+.113*gallop)
        flex=effort*fold
        stride=length*step+(.039 if fore else -.076)
        if flight:
            arch=math.sin(math.pi*passage)
            span=math.sin(math.pi*max(.0,min(1.,passage+.16*side)))
            lift+=(.113+.201*span-lift)*flight
            flex+=(.148+.911*span-flex)*flight
            strike=(.018+.318*passage-.191*arch if fore else -.342+.486*passage-.114*arch)
            stride+=(strike+.041*left-stride)*flight
        toe=np.array((body[0]+left*.244,.112,body[2]+axle+stride))
        # Place the U-shaped shoes on the local slope. Both branches, the
        # two heels and the rounded toe contribute to the support height.
        # At the edge of a step, clamp the normal and favour stable contact.
        foot=_cx(.558*flex)
        if land:
            across=ground(toe+(.079,0.,.034))-ground(toe+(-.079,0.,.034))
            along=ground(toe+(.0,0.,.137))-ground(toe+(.0,0.,-.069))
            dx=land*max(-.46,min(.46,across/.158))
            dz=land*max(-.46,min(.46,along/.206))
            xdir=_cunit(np.array((1.,dx,0.)))
            normal=_cunit(np.array((-dx,1.,-dz)))
            foot=np.column_stack((xdir,normal,np.cross(xdir,normal)))@foot
            contacts=_HOOF_RIM@foot.T
            high=max(ground(toe+point)-point[1] for point in contacts)
            toe[1]=high if g.grounded else max(.112,high)
        toe[1]+=lift
        # Last link points back on the foreleg, forward on the hind leg.
        # Spread residual extension over all three links on uneven ground.
        angle=math.atan2(toe[2]-attach[2],attach[1]-toe[1])-side*((.085 if fore else .179)+.89*flex)
        angle=max(-1.374,min(1.374,angle))
        axis=np.array((-.055*left,math.cos(angle),-math.sin(angle)))
        delta=toe-attach
        scale=max(1.,math.sqrt(float(delta@delta))/1.183)
        hock=toe+axis*(.341*scale)
        b=hock-attach
        ratio=math.sqrt(float(b@b))/.883
        natural=.953 if fore else .988
        excess=ratio-natural
        size=natural+.5*(excess+math.hypot(excess,.029))
        size+=.022*min(1.,flex)
        knee=_bend(attach,hock,np.array((.061*left,.0,-side)),.46*size,.423*size)
        key=400+j*4
        segment(key,attach,knee,.455)
        segment(key+1,knee,hock,.412)
        segment(key+2,hock,toe,.346)
        apply(key+3,toe,foot)
    # A loop at each bit ring leads around that side of the neck.
    # The last links gather behind the mane in the free hand. These six
    # sections keep the far rein out of the neck, even when the poll turns.
    hand=yaw.T@(d[166,:,3]-root)
    hold=_cease((g.ride_mix-.31)/.58)
    hand=hand*hold+(body+bend@np.array([.0,.731,.359]))*(1.-hold)
    for i,sign in enumerate((-1.,1.)):
        bit=poll+head_basis@np.array((.186*sign,-.412,.397))
        points=[bit]
        loose=.008*math.sin(g.clock*2.53)+.017*g.canter*math.sin(g.hooves+.41*sign)
        for x,y,z,slack in ((.251,.173,.677,.87),(.295,.206,.446,1.),
                            (.281,.304,.203,.81),(.225,.438,.019,.43),
                            (.128,.554,-.083,.17)):
            points.append(neck+neck_basis@np.array((x*sign,y+loose*slack,z)))
        points.append(hand)
        rows=(397,398,399,416,417,418) if not i else (419,420,421,422,423,424)
        for row,a,b in zip(rows,points,points[1:]):
            segment(row,a,b,1.)


# Offsets 465..499 belong to the coast wildlife. The shoulder rotation moves
# the wrist pivot, so the two halves never separate while the bird glides.
def court_ravens(g,show):
    c=g.clock
    for j in range(7):
        group=0 if j<3 else (1 if j<5 else 2)
        x,y,z,rx,rz,speed=((-.4,95.2,-642.,29.,15.9,.337),
                           (-321.,48.,-311.,33.,14.,-.343),
                           (341.,136.,-322.,23.,13.,.414))[group]
        if (x-g.x)**2+(z-g.z)**2>322.**2:continue
        k=j-(0,3,5)[group]
        t=c*speed+.878*k+.433*math.sin(.193*c+.74*j)+.487*group
        alpha=1.73*j+.57*c
        rx*=1.+.117*k
        rz*=1.+.069*k
        # An answering bell disturbs the pair over the salt flats.
        alarm=max(g.bell_left,g.bell_right)/2.61 if group==1 else 0.
        up=math.sin(alpha)*2.173+1.161*math.sin(2.*t)+2.13*k
        flap=2.54*c*math.tau+2.16*j+.86*math.sin(1.184*c)
        pulse=_cease((.711+math.sin(c*1.22+.95*j))*.822)
        pulse=min(1.,pulse+alarm)
        lift=math.sin(flap)*pulse
        turn=math.atan2(speed*rx*math.cos(t),-speed*rz*math.sin(t))
        bank=.194*math.cos(t)+(.24 if speed>0. else -.23)
        basis=_cy(turn)@_cx(-.053*math.cos(alpha)-.053*lift)@_cz(bank)
        point=np.array((x+rx*math.sin(t),y+up-.061*lift,z+rz*math.cos(t)))
        index=465+j*5
        show(index,point,basis)
        for i,s in enumerate((-1.,1.)):
            shoulder=point+basis@np.array((s*.081,.044,.113))
            wing=basis@_cz(s*(.071+.847*lift))@_cx(.043+.114*math.cos(flap)*pulse)
            show(index+1+i*2,shoulder,wing)
            hand=shoulder+wing@np.array((s*.48,.0,.061))
            tip=wing@_cz(s*(-.164-.471*math.cos(flap)*pulse))@_cy(s*.172*max(.0,lift))
            show(index+2+i*2,hand,tip)

def trail_pose(g,d,set_pose):
    """Render-only contact history. An event stays where the sole hit.
    Fixed pose rows are recycled only after the oldest visible puff expires.
    Changing levels, recalling or restoring never brings old prints along."""
    now=g.clock
    riding=getattr(g,'ride_mix',0.)>.942
    soles=(403,407,411,415) if riding else (159,160)
    feet=tuple((float(d[i,0,3]),float(d[i,1,3]),float(d[i,2,3])) for i in soles)
    prev=getattr(g,'_track_sample',None)
    keep=prev and .0<=now-prev[0]<.222 and prev[1]==g.outside and math.hypot(
            g.x-prev[2],g.z-prev[3])<5.7 and abs(g.y-prev[4])<2.8
    current=[(e,q,r,h) for e,q,r,h in getattr(g,'_dust',()) if keep and .0<=now-e<.46]
    remember=dict(getattr(g,'_stamp',{})) if keep else {}
    def land(idx,x,y,z,size,delay=.149):
        if now-remember.get(idx,-2.)<delay:return
        remember[idx]=now
        current.append((now,(x,y+.024,z),size,g.heading+1.611*idx))
    if keep and g.grounded and not g.motion and g.alive:
        if not prev[6]:
            land(6,g.x,g.y,g.z,.912 if riding else .657)
        elif g.speed>2.23 and g.action!='dodge' and prev[5]==riding and d[28,0,3]>1.23:
            for i,((x,y,z),(_,last,_)) in enumerate(zip(feet,prev[7])):
                if abs(y-g.y)>.73 or last<y+.003:continue
                floor=g.floor(x,z,g.y+.43)
                if y-floor<.159 and y>floor-.177:
                    land(i,x,floor,z,min(.513,.05+.031*g.speed),.221 if riding else .27)
        if g.action=='dodge' and .267<g.phase01<.54:land(5,g.x,g.y,g.z,.503,.32)
        for i in (4,7):
            if i>=len(g.foes):continue
            f=g.foes[i]
            if f.action=='attack' and f.pattern=='slam' and .284<=f.phase01<.491 and f.alive:
                x=f.x+math.sin(f.heading)*1.727
                z=f.z+math.cos(f.heading)*1.727
                if (x-g.x)**2+(z-g.z)**2<22.**2:land(10+i,x,f.y,z,1.762,.613)
    g._track_sample=now,g.outside,g.x,g.z,g.y,riding,g.grounded,feet
    g._dust=current[-10:]
    g._stamp=remember
    for j,(born,pt,size,h) in enumerate(g._dust):
        phase=(now-born)/.46
        y=phase*(.87-.51*phase)*size
        spread=size*(.301+1.17*phase)*min(1.,(1.-phase)*3.283)
        rad=max(.001,spread)
        set_pose(584+j,(pt[0],pt[1]+y,pt[2]),_cy(h)@np.diag((rad,rad*(1.-phase),rad)))
