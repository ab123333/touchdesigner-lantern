"""Stationary architecture, fixtures and the shared scene data texture."""
import numpy as np
from math import sin,cos,tau

TUBES=((-20,-5,5.85,12),(18,-10,4,12),(0,-15,-18,-12.35))


class BlockMesh:
    def __init__(self,sop):
        self.s=sop
        self.colors={}
        self.kind=0.
    def part(self,g,vs,faces,color):
        if color not in self.colors:
            self.colors[color]=tuple(int(color[i:i+2],16)/255. for i in (0,2,4))+(1.,)
        pts=[]
        for v in vs:
            p=self.s.appendPoint()
            p.P=v
            p.Cd=self.colors[color]
            p.uv=(float(g),self.kind,0.)
            pts.append(p)
        for face in faces:
            poly=self.s.appendPoly(len(face),closed=True,addPoints=False)
            for j,k in enumerate(face):poly[j].point=pts[k]
    def box(self,g,center,size,color):
        x,y,z=center
        w,h,d=[v*.5 for v in size]
        self.part(g,[(x+i*w,y+j*h,z+k*d) for k in (-1,1) for j in (-1,1) for i in (-1,1)],
            ((0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)),color)
    def rod(self,g,a,b,radius,color,n=10,caps=True):
        v=np.array(b)-a
        l=np.linalg.norm(v)
        v=v/l
        h=np.cross(v,(0,1,0) if abs(v[1])<.92 else (1,0,0))
        h=h/np.linalg.norm(h)
        k=np.cross(v,h)
        points=[tuple(p+radius*(cos(tau*i/n)*h+sin(tau*i/n)*k)) for p in (a,b) for i in range(n)]
        faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        if caps:faces.extend([tuple(range(n)),tuple(reversed(range(n,n*2)))])
        self.part(g,points,faces,color)


def architecture(m):
    grey='908376'
    steel='665f53'
    dark='364746'
    white='b67a42'
    orange='e2a654'
    def box(x,y,z,w,h,d,c=grey):
        m.box(0,(x,y,z),(w,h,d),c)
    def rod(a,b,r,c,n=10,caps=True):
        m.rod(0,a,b,r,c,n,caps)
    for l,r,b,t,y in PANELS:
        x,z=(l+r)/2,(t+b)/2
        m.kind=1.
        box(x,y-.225,z,r-l,.45,t-b,'989081')
        m.kind=2.
        box(x,y-.53,z,r-l-.05,.17,t-b-.05,steel)
    for l,r,b,t,y,h in FOUNDRY_WALLS:
        x,z=(l+r)/2,(b+t)/2
        m.kind=1.
        box(x,(y+h)/2,z,r-l,h-y,t-b,'847b6d')
        m.kind=2.
        box(x,y+.17,z,r-l+.06,.34,t-b+.06,steel)
        box(x,y+.39,z,r-l+.085,.085,t-b+.085,'a77546')
    # Outer enclosure with repeating buttresses and heavy corbels.
    for x in (-27,25):
        box(x,-3,0,.65,32,49)
        for z in range(-21,23,5):
            box(x-math.copysign(.6,x),-3,z,1,32,1,steel)
    for z in (-43,23):
        box(0,-3,z,55,33,.5)
        for x in range(-24,24,6):
            box(x,-3,z-math.copysign(.6,z),1,32,1,steel)
    box(0,13,0,56,1,50,steel)
    for z in range(-20,22,6):
        box(0,12,z,54,1,1,dark)
        for x in (-18,-6,6,18):
            box(x,11.45,z,6,.18,.36,white)
    for x in (-4.25,4.25):
        for z in (-4.25,4.25):
            for y in (-10,-5,0,5):
                box(x,y-.34,z,1.5,.55,1.5,steel)
                box(x,y+.06,z,1.43,.14,1.43,orange)
            box(x,8.4,z,1.5,1.1,1.5,dark)
            box(x,4.9,z,1.23,.25,1.23,white)
    # Crown umbilicals. Perpendicular pipes at different heights mark the hub.
    for x,r in [(-2.3,.47),(-1.47,.26),(1.8,.18)]:
        rod((x,4.87,-13),(x,4.87,20),r,steel,16)
        for z in range(-11,20,4):
            rod((x,4.87,z),(x,4.87,z+.18),r+.09,dark,16)
    for z in (-2.7,2.7):
        rod((-24,6.6,z),(22,6.6,z),.76,grey,16)
        for x in range(-21,22,5):rod((x,6.6,z),(x+.19,6.6,z),.88,steel,16)
    # Tunnels are hollow polygonal barrels. Steel rings frame both entrances.
    for x,y,z0,z1 in TUBES:
        for z in np.linspace(z0,z1,5):
            rod((x,y+1.35,z-.09),(x,y+1.35,z+.09),2.24,steel,24,False)
            rod((x,y+1.35,z-.10),(x,y+1.35,z+.10),2.51,dark,24,False)
            for side in (-1,1):
                box(x+2.05*side,y+1.05,z,.13,.53,.11,white)
        rod((x,y+1.35,z0),(x,y+1.35,z1),2.41,'87959c',24,False)
    for x0,x1,y,z in [(-16,-10.6,0,0),(-9.4,-4,0,0),(-16,-4,-5,16),(4,14,-10,0)]:
        rod((x0,y-1.46,z),(x1,y-1.46,z),1.44,steel,20)
        for x in np.linspace(x0+.22,x1-.22,4):
            rod((x-.1,y-1.47,z),(x+.1,y-1.47,z),1.45,dark,20)
        for k in (-1,1):
            box((x0+x1)*.5,y+.008,z+k*1.22,x1-x0,.016,.078,orange)
    for x in (-10.85,-9.15):
        for j in range(-5,6):
            box(x,.018,.228*j,.38,.029,.223,orange if j%2 else dark)
    for x,z,y,low in [(-20,2.54,0,-5),(16,-2.21,0,-10),(-13,8.03,0,-5)]:
        for a in (-.53,.53):
            rod((x+a,low,z),(x+a,y+.92,z),.071,orange)
        for j in range(int((y-low)*3)+1):
            rod((x-.53,low+.14+j/3.,z),(x+.53,low+.14+j/3.,z),.048,steel)
    # Riveted valve markers.
    for x,y,z in [(-21.45,-5,18.54),(20.82,-10,1.65)]:
        box(x,y+1.86,z,.28,3.72,.34,dark)
        box(x,y+2.45,z,.33,1.92,.38,orange)
    # Route chevrons are anchored to floors, including on the return level.
    for x,y,z,dx,dz in [(0,0,-6,0,1),(-1,0,0,-1,0),(-5.3,0,0,-1,0),
              (-8.15,0,0,-1,0),(-13,0,0,-1,0),(-19.8,0,.5,0,1),(-20,-5,7,0,1),
              (-17,-5,16,1,0),(-6,-5,16,1,0),(4.9,-5,16,1,0),(13,-5,16,1,0),
              (18,-10,13,0,-1),(18,-10,6,0,-1),(15,-10,0,-1,0),(5,-10,0,-1,0),
              (0,-10,-1,0,-1),(0,-10,-6,0,-1),(0,-15,-13,0,-1)]:
        for k in (-1,1):
            rod((x-.3*dx+.39*dz*k,y+.015,z-.3*dz-.39*dx*k),
                (x+.28*dx,y+.015,z+.28*dz),.059,orange,5)
    m.kind=4.
    # The catch pool and pressure chamber. Two valves release it in stages.
    m.box(19,(8,-9.34,0),(8,.18,7),'27788a')
    # Leave an open dry slot around the final lift and its below-grade tunnel.
    box(0,-12.15,8.5,54,.28,31,'285564')
    for side in (-1,1):
        box(side*15.6,-12.15,-13.1,22.8,.28,12.2,'285564')
    m.kind=2.
    for side in (-1,1):
        box(side*4.25,-13.8,-13.1,.37,4.5,12.2,steel)
    for x,z in [(-20,2.25),(16,-3.58),(-13,7.2)]:
        for dx in (-.7,.7):
            box(x+dx,.045,z,.2,.09,1.37,orange)
    # Paired teal studs at the entrances to the maintenance loop,
    # amber duct and hoops around the outside of the east barrel.
    for x,y,z in [(-13,0,1.85),(-13,-5,14.2),(8,-10,2.2),(0,-10,4.5),
                  (14.4,-10,4.3),(14.4,-10,11.7)]:
        for side in (-1,1):
            box(x+.92*side,y+.018,z,.093,.032,.64,'81efc9')
    for z in (4.6,6.7,8.9,11.25):
        box(14.4,-6.75,z,2.65,.19,.16,steel)
        box(14.4,-6.9,z,.85,.10,.14,white)
        rod((13.34,-10,z),(13.34,-6.75,z),.106,steel)
    for i in (-1,1):
        rod((.2,-6.4,7.+i*.61),(9.27,-6.4,7.+i*.61),.245,steel,12)
        for x in (1.6,4.8,8.):
            rod((x,-6.4,7.+i*.61),(x+.17,-6.4,7.+i*.61),.28,orange,12)
    build_galleries(m)
    build_waterworks(m)
    build_foundry(m)
    m.kind=0.
    build_fittings(m,FIXTURES)
    build_equipment(m)
    build_wardens(m)


def onCook(s):
    s.clear()
    s.pointAttribs.create('uv')
    s.pointAttribs.create('Cd')
    architecture(BlockMesh(s))


def landing_pitch(g):
    """Lift the view slightly when a step behind the traveller hides the feet.

    Only consider nearby shelves on the camera side. Turning back to inspect a
    step or looking up removes the assist without changing the player's pitch.
    """
    if (not getattr(g,'in_foundry',False) or g.pitch<=0. or g.motion
            or g.y<=-32.6 or g.locked>=0):
        return 0.
    direction=(-sin(g.yaw),-cos(g.yaw))
    extra=0.
    for l,r,b,t,y in STEPS:
        rise=y-g.y
        if not .55<rise<2.05:continue
        near,far=0.,3.55
        for p,d,a,h in ((g.x,direction[0],l,r),(g.z,direction[1],b,t)):
            if abs(d)<1.e-6:
                if p<a or p>h:far=-1.
            else:
                u,v=(a-p)/d,(h-p)/d
                near=max(near,min(u,v))
                far=min(far,max(u,v))
        if far>near:
            extra=max(extra,math.atan2(rise-.43,max(.83,near))-g.pitch)
    return min(.34,extra)*min(1.,g.pitch/.28)


def camera(g):
    # Retract the camera boom against real walls, lintels and floors.
    # Lift the camera during a duel to keep the target above the hero's ears.
    bias=0. if g.first else g.lock_mix
    tilt=g.pitch+.31*bias
    if getattr(g,'coast_live',False) and not g.outside and g.locked==4:
        # The forge floor is twelve metres across. Frame the hammer head
        # and both vent rows even when the boom backs up to the entry rail.
        tilt-=.352*bias
    seated=getattr(g,'ride_mix',.0)
    tall=getattr(g,'coast_live',False)
    shoulder=(1.283+.721*seated if tall else 1.13+.887*seated)
    target=np.array([g.x,g.y+shoulder,g.z])
    dt=max(0.,g.clock-g.camera_clock)
    g.camera_clock=g.clock
    if g.first:
        g.edge_tilt=0.
        return target+np.array([0,.564 if tall else .32,0]),.0,g.yaw,tilt
    last=getattr(g,'edge_tilt',0.)
    assist=landing_pitch(g)
    rate=15. if assist>last else 7.5
    g.edge_tilt=last+(assist-last)*(1.-math.exp(-rate*dt))
    tilt=min(tilt+g.edge_tilt,max(tilt,.98))
    f=np.array((sin(g.yaw)*cos(tilt),-sin(tilt),cos(g.yaw)*cos(tilt)))
    # Retract the shoulder with the boom instead of snapping sideways at walls.
    arm=-f+np.array([cos(g.yaw),0.,-sin(g.yaw)])*(.145+.14*bias)
    dist=_clip_boom(g,target,arm,4.85+1.71*seated)
    # Move in immediately for collision and ease back out as space opens up.
    g.boom=min(dist,g.boom+(dist-g.boom)*(1.-math.exp(-10.*dt)))
    return target+g.boom*arm,g.boom,g.yaw-.188*bias,tilt


def _clip_boom(g,target,arm,dist,subject=None,ignore=None):
    """Shorten a third-person or portrait camera against the same solids."""
    portrait=subject is not None
    if subject is None:subject=g
    walls=g.walls+list(g.solids())
    # The coastline has tilted, rough meshes around each collision hull.
    # Reserve room for the near plane and the shoulder lift on the final ray.
    coast=getattr(g,'outside',False) and getattr(g,'coast_live',False)
    margin=.208 if coast else .08
    retreat=(.217 if coast else .125) if portrait else (.428 if coast else .17)
    solids=len(walls)
    detail=getattr(g,'view_index',None) if coast else None
    if detail is not None:walls.extend(detail.at(subject.x,subject.z))
    if coast and tide_near(subject.x,subject.z):
        walls.extend(g.chapel.occluders())
    for i,bounds in enumerate(walls):
        if ignore is not None and ignore(bounds):continue
        a,b,c,d,base,top=bounds
        pad=margin
        if portrait or i>=solids:
            # A subject beside a post may start inside the camera margin.
            # Leave room on its open side without permitting the eye through
            # the solid on the far side. The combat camera is unchanged.
            x,y,z=target
            gap=max(a-x,x-b,c-z,z-d,base-y,y-top)
            if gap<=0. and i>=solids:continue  # Walk out from under an overhang.
            if 0.<gap<=margin:pad=gap*.72
        lo,hi=0.,dist
        for p,delta,l,r in zip(target,arm,(a,base,c),(b,top,d)):
            if abs(delta)<1e-6:
                if not l-pad<=p<=r+pad:hi=-1;break
            else:
                u,v=(l-pad-p)/delta,(r+pad-p)/delta
                lo=max(lo,min(u,v))
                hi=min(hi,max(u,v))
        if hi>=lo and hi>0:dist=max(.09,min(dist,lo-retreat))
    if abs(arm[1])>.01:
        for a,b,c,d,y in g.panels:
            hit=(y+(-.72 if arm[1]>0 else .12)-target[1])/arm[1]
            if not 0.<hit<dist:continue
            q=target+arm*hit
            if a-.2<q[0]<b+.2 and c-.2<q[2]<d+.2:dist=max(.09,hit-.18)
    # A lock-on view can lift the eye above an arched pipe even if its
    # side walls were missed. Clip the boom against each actual barrel.
    for x,y,z0,z1 in TUBES:
        if abs(x-subject.x)>7. or abs(y-subject.y)>6.:continue
        v=target[:2]-np.array([x,y+1.35])
        a=arm[:2]@arm[:2]
        b=arm[:2]@v
        disc=b*b-a*(v@v-2.1**2)
        if disc<0. or a<1e-8:continue
        for hit in ((-b-math.sqrt(disc))/a,(-b+math.sqrt(disc))/a):
            if 0.<hit<dist and z0-.18<=target[2]+hit*arm[2]<=z1+.18:
                dist=max(.12,hit-.06)
    return dist


def transforms(g,bones):
    data=np.zeros((144,3,4),dtype='f')
    data[:20,:,:3]=np.eye(3)
    for k,i,x,y,z,a in FIXTURES:
        r=np.eye(3)
        if k in ('wheel','lever'):
            origin=np.array((x,y+(1.2 if i<3 else .85),z))
            u=g.anim[i]*(tau*.86 if i<=2 else -1.12)
            c,s=cos(u),sin(u)
            axis=np.array(((cos(a),0,sin(a)),(0,1,0),(-sin(a),0,cos(a))))
            rot=np.array(((c,-s,0),(s,c,0),(0,0,1)) if i<3 else ((1,0,0),(0,c,-s),(0,s,c)))
            r=axis@rot@axis.T
            data[i,:,:3]=r
            data[i,:,3]=origin-r@origin
        elif k=='gate':data[i,1,3]=4.26*g.anim[i]
        elif k=='lift':data[i,1,3]=g.lifts[i]-y
        elif k=='grate':data[i,1,3]=-6.2*g.anim[i]**2
        elif k=='cache':data[i,1,3]=-50. if i in g.found else .05+.045*sin(g.clock*3)
    data[19,1,3]=-g.anim[1]*.46-g.anim[2]*2.
    eye,dist,azimuth,tilt=camera(g)
    data[28,0]=(*eye,dist)
    data[28,1]=azimuth,tilt,g.heading,g.clock
    data[28,2]=g.x,g.y,g.z,g.focus or 0
    data[29,0]=g.clock,g.region,g.prompt,g.notice if g.toast>0 else 0
    data[29,1]=int(g.west)+int(g.east),len(g.found),g.map_open,g.won
    data[29,2]=g.x,g.z,g.yaw,g.y
    data[30,0]=g.west,g.east,g.short_w,g.short_e
    data[30,1,0]=g.mouse_active
    pose_equipment(data,g,bones)
    pose_wardens(data,g)
    if hasattr(g,'in_foundry'):pose_foundry(data,g)
    return data
