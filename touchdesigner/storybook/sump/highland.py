"""One surveyed road for the landscape mesh, collision, compass and vellum map.

Points are (east, elevation, north, radius), measured in metres. Sections across
open air are separate from the continuous lands. The drawbridge can be lowered
from the far side. Nothing in this module needs UE, TouchDesigner or an editor.
"""
import math

PILGRIM=((0,73,-6,9),(0,73,0,10),(-4,71,14,11),(1,68,25,12),
         (7,65,37,10),(0,63,51,12))
WEST_WAY=(PILGRIM[-1],(-16,61,52,6),(-29,58,58,7),(-37,57,68,6))
WEST_KIRK=((-37,57,86,6),(-46,57,92,9),(-52,57,101,12),(-44,59,112,7),(-35,60,116,6))
EAST_WAY=(PILGRIM[-1],(17,62,52,8),(30,62,61,7),(42,64,72,9),(47,65,82,6))
EAST_SPIRE=((47,65,96,6),(47,67,105,11),(38,67,114,8),(32,66,116,6))
CROSS_ROAD=((-10,60,116,6),(0,62,116,12),(10,64,116,6))
HIGH_ROAD=((0,62,116,12),(0,63,129,6))
WIND_STAIR=((0,68,151,6),(-12,71,159,7),(-20,74,170,7),(-16,77,181,9),
            (-6,79,187,10),(0,80,190,12),(0,80,202,15))
# No physical collision on the broken-down interchange until the winch has turned.
SPANS=(
    (WEST_WAY[-1],WEST_KIRK[0],2.02),
    (EAST_WAY[-1],EAST_SPIRE[0],1.94),
    (WEST_KIRK[-1],CROSS_ROAD[0],1.83),
    (CROSS_ROAD[-1],EAST_SPIRE[-1],1.98),
    (HIGH_ROAD[-1],WIND_STAIR[0],2.37),
    (PILGRIM[-1],CROSS_ROAD[1],1.72))
LANDS=(PILGRIM,WEST_WAY,WEST_KIRK,EAST_WAY,EAST_SPIRE,CROSS_ROAD,HIGH_ROAD,WIND_STAIR)
ROAD_EDGES=tuple((a,b) for road in LANDS for a,b in zip(road,road[1:]))
HIGHLAND_CAMPS=((-2.64,72.7,4.8),(-3.8,63.,49.),(3.1,62.,115.9),(3.5,80.,187.7))
HIGHLAND_SEALS=((-52.,57.,101.),(47.,67.,105.))
HIGHLAND_WINCH=(-3.,62.,108.)
HIGHLAND_GATE=(0.,63.,126.)
HIGHLAND_CRYPT=(0.,80.,196.)
HIGHLAND_MENDICANT=(2.45,72.1,8.1)
WEST_CHASM=(.427,.55)
NORTH_CHASM=(.501,.61)
# Swaying bells in the eastern walk and one high above the last fallen arch.
BELL_SWINGS=((1,.47,1.78,.0),(3,.39,2.13,.51),(3,.66,2.13,3.37),(4,.326,2.45,1.17))
# Architecture positions used for collision and the camera probe.
HIGHLAND_TREES=((-8.68,5.31,.81),(6.69,13.72,.77),(-10.,19.,.5),(10.,29.,.83),
                (6.,48.,.75),(-22.,59.8,.45),(-41.,65.,.46),(-56.,95.,1.28),
                (-57.,107.,.8),(-40.,116.,.56),(34.,70.,.66),(49.,80.,.46),
                (52.,104.,.78),(33.,113.,.41),(-8.,119.,.66),(-16.,165.,.47),
                (-24.,171.,.45),(3.57,155.,.48),(-9.,184.,.87),(8.,192.,.79))
HIGHLAND_GATES=((0.,-4.,0.,3.6,10.),(0.,126.,0.,2.6,12.5),(0.,198.,0.,3.51,16.))
PILGRIM_SIGHTS=(
    (PILGRIM[1:]),WEST_WAY+WEST_KIRK[:3],WEST_KIRK[2:]+CROSS_ROAD[:2],
    EAST_WAY+EAST_SPIRE[:2],EAST_SPIRE[1:]+CROSS_ROAD[2:0:-1],HIGH_ROAD+WIND_STAIR[:-1]+(HIGHLAND_CRYPT,))
def trail_length(road):
    return sum(math.dist(a[:3],b[:3]) for a,b in zip(road,road[1:]))
TRAIL_LENGTHS=tuple(map(trail_length,PILGRIM_SIGHTS))
ROAD_TOTAL=min(sum(TRAIL_LENGTHS)+TRAIL_LENGTHS[i]-TRAIL_LENGTHS[i-1] for i in (2,4))

def across_span(i,t,lateral=0.):
    a,b,_=SPANS[i]
    u,v=b[0]-a[0],b[2]-a[2]
    length=math.hypot(u,v)
    return (a[0]+u*t+v*lateral/length,a[1]+t*(b[1]-a[1]),a[2]+v*t-u*lateral/length)


def bell_arc(i,clock):
    span,t,tempo,phase=BELL_SWINGS[i]
    return math.sin(clock*tempo+phase)*1.23


def bell_position(i,clock):
    span,t,_,_=BELL_SWINGS[i]
    a=bell_arc(i,clock)
    x,y,z=across_span(span,t,4.18*math.sin(a))
    return x,y+4.95-4.18*math.cos(a),z


def _hill_edges():
    tiles={}
    for a,b in ROAD_EDGES:
        x,y,z,w=a
        dx,dy,dz,dw=(q-p for q,p in zip(b,a))
        inv=1./(dx*dx+dz*dz)
        bb=max(w,b[3])+5.
        for i in range(math.floor((min(x,b[0])-bb)/8.),math.floor((max(x,b[0])+bb)/8.)+1):
            for j in range(math.floor((min(z,b[2])-bb)/8.),math.floor((max(z,b[2])+bb)/8.)+1):
                tiles.setdefault((i,j),[]).append((x,y,z,w,dx,dy,dz,dw,inv))
    return tiles


_HILL_TILES=_hill_edges()


def _ravine(x,z):
    """Same signed distance profile as the tessellator. The fringes slope into a ravine."""
    elev=-99.
    cap=999.
    wave=math.sin(x*.407+z*.092)+.73*math.sin(z*.36-x*.175)
    small=math.sin(x*1.26+z*.74)*math.cos(z*.87-x*.61)
    for x0,y0,z0,w,dx,dy,dz,dw,inv in _HILL_TILES.get((math.floor(x/8.),math.floor(z/8.)),()):
        a,b=x-x0,z-z0
        t=min(1.,max(0.,(a*dx+b*dz)*inv))
        dist=math.hypot(a-dx*t,b-dz*t)
        width=w+t*dw
        shoulder=max(0.,dist-2.)
        height=y0+dy*t-.041*dist+.032*small+.034*wave
        height+=min(1.,.204*shoulder)*(.47*wave+.154*small+.28)
        height-=.113*shoulder**1.18+max(.0,dist-width-.63*wave)**1.29*6.92
        if height>elev:elev=height
        # Intersect a shallow cone about each centreline. A high hairpin that
        # overlaps a low reach must not turn the lower lane into a cliff.
        if dist<15.:cap=min(cap,y0+dy*t+.083+.329*dist)
    elev=min(elev,cap)
    if elev<44.:return max(2.,elev)
    # Keep dirt and grass off the deck. The aprons emerge from the rock,
    # including at the high end of a bank, with at most a 1:3 gradient.
    for a,b,w in SPANS[:-1]:
        u,v=b[0]-a[0],b[2]-a[2]
        length=math.hypot(u,v)
        t=((x-a[0])*u+(z-a[2])*v)/length
        q=abs((x-a[0])*v-(z-a[2])*u)/length
        if q>w+8. or t< -8. or t>length+8.:continue
        lip=a[1]+(b[1]-a[1])*max(.0,min(1.,t/length))
        margin=max(-t,t-length,0.)
        lip+=max(margin,q-w-.6)*.309-.035
        elev=min(elev,lip)
    # Give the two landings an approach from either side. The winch
    # releases a raised centre section, not the buried stone abutments.
    if abs(x)<5.6 and (46.<z<61. or 106.<z<121.):
        d=max(abs(x)-1.72,0.)
        grade=63.-(z-51.)/65.
        back=max(.0,51.-z,z-116.)
        ramp=max(.0,min(z-47.,60.-z) if z<61. else min(z-107.,120.-z))
        toe=grade-.013-.294*math.hypot(back,d)
        elev+=max(.0,toe-elev)*min(1.,ramp*.43)*min(1.,(5.6-abs(x))*.82)
    return elev


# Cache the continuous triangle mesh once a tile is visited. No long-range
# noise can send a knight walking on an invisible overhang.
from functools import lru_cache

HEATH_STEP=.4
_COAST_GRID=None

def install_coast(height):
    """Install the same immutable half-resolution triangle lattice drawn in UE."""
    global _COAST_GRID
    if height is None:_COAST_GRID=None
    else:
        if height.shape!=(577,577):raise ValueError('incompatible coast grid')
        _COAST_GRID=height.tolist()
    _heath_sample.cache_clear()

def lowlands(x,z):
    u,v=(x+576.)*.5,(z+896.)*.5
    if not 0.<=u<576. or not 0.<=v<576.:return -8.
    i,j=int(u),int(v)
    a,b=u-i,v-j
    row,nextrow=_COAST_GRID[j],_COAST_GRID[j+1]
    if a+b<=1.:return row[i]*(1.-a-b)+a*row[i+1]+b*nextrow[i]
    return nextrow[i+1]*(a+b-1.)+(1.-b)*row[i+1]+(1.-a)*nextrow[i]

def _heath_height(x,z):
    if _COAST_GRID is None:return _ravine(x,z)
    y=lowlands(x,z)
    if abs(x)>=80. or z<=-24. or z>=228.:return y
    crown=_ravine(x,z)
    # Preserve the inset around every bridge and the abyss. A tiny slope at
    # either side of the pass transitions to the coastal roads, never over them.
    # The approach from the quarry shares the end of the eastern span.
    # The coarse grade would bury the last 80 cm of the deck in a 1.43 m
    # step. Cap it with the same ramp as the masonry, falling off at 1:3.
    if 35.<x<59. and 85.<z<109.:
        lateral=max(.0,abs(x-47.)-2.57)
        inset=max(.0,z-96.)
        y=min(y,64.965+.309*max(inset,lateral))
    return max(crown,y)


@lru_cache(maxsize=12000)
def _heath_sample(i,j):
    return _heath_height(i*HEATH_STEP,j*HEATH_STEP)


def heath_height(x,z):
    if _COAST_GRID is not None and (abs(x)>=80. or z<=-24. or z>=228.):return lowlands(x,z)
    u,v=x/HEATH_STEP,z/HEATH_STEP
    i,j=math.floor(u),math.floor(v)
    a,b=u-i,v-j
    y1,y2=_heath_sample(i+1,j),_heath_sample(i,j+1)
    if a+b<=1.:return _heath_sample(i,j)*(1.-a-b)+a*y1+b*y2
    return _heath_sample(i+1,j+1)*(a+b-1.)+(1.-b)*y1+(1.-a)*y2


def bridge_height(x,z,shortcut=False,collapse=0.):
    y=-99.
    for i,(a,b,w) in enumerate(SPANS):
        if i==5 and not shortcut:continue
        u,v=b[0]-a[0],b[2]-a[2]
        t=((x-a[0])*u+(z-a[2])*v)/(u*u+v*v)
        if not .0<=t<=1.:continue
        q=abs((x-a[0])*v-(z-a[2])*u)/math.hypot(u,v)
        if q>w+.04:continue
        if i==0 and WEST_CHASM[0]<t<WEST_CHASM[1]:continue
        if i==4 and NORTH_CHASM[0]<t<NORTH_CHASM[1] and collapse>=.64:continue
        y=max(y,a[1]+t*(b[1]-a[1]))
    return y


def court_floor(x,z,shortcut=False,collapse=0.):
    return max(heath_height(x,z),bridge_height(x,z,shortcut,collapse))

def pilgrim_post(distance=365.):
    """Surveyed from the shorter complete walk to the cathedral threshold."""
    left=ROAD_TOTAL-distance
    route=PILGRIM_SIGHTS[-1]
    for a,b in zip(route[::-1],route[-2::-1]):
        length=math.dist(a[:3],b[:3])
        if left<=length:
            return tuple(x+(y-x)*left/length for x,y in zip(a[:3],b[:3]))
        left-=length
    raise ValueError('distance precedes the high road')


LAST_POST=pilgrim_post()
PILGRIM_CHARM=(LAST_POST[0]-1.86,LAST_POST[1],LAST_POST[2]-1.24)
WANDERING_PILLARS=((-6.2,6.3,4.84),(5.9,6.3,5.98),(1.65,17.1,2.35),(-8.75,16.8,6.43),
                   (-9.64,24.31,3.67),(7.51,23.79,2.26),(12.8,35.,7.1),(-.51,36.,4.18),
                   (-12.5,47.8,4.),(-19.,58.,4.46),(12.,55.9,3.3),(39.54,81.,8.6),
                   (-41.6,89.8,2.8),(-48.,111.6,6.7),(-12.,162.,5.3),(-15.,176.,6.3))


def highland_barriers():
    def pier(x,z,r,h):
        y=heath_height(x,z)
        return (x-r,x+r,z-r,z+r,y-2.,y+h)
    for x,z,h in WANDERING_PILLARS:yield pier(x,z,.483,h)
    for x,z,s in HIGHLAND_TREES:yield pier(x,z,.55*s,7.*s)
    for x,y,z in (*HIGHLAND_CAMPS,*HIGHLAND_SEALS,HIGHLAND_WINCH,PILGRIM_CHARM,HIGHLAND_MENDICANT):
        yield pier(x,z,.308,1.35)
    for x,y,z in HIGHLAND_SEALS:
        for s in (-1.,1.):
            for j in range(4):yield pier(x+s*4.61,z+3.23*j-5.26,.43,5.6)
        if x>0.:
            yield pier(x+7.6,z+2.51,2.95,15.)
            yield pier(x-6.81,z+5.7,2.41,16.)
        else:yield pier(x-8.1,z+2.6,3.31,9.)
    for x,z,az,w,h in HIGHLAND_GATES:
        for s in (-1.,1.):
            yield pier(x+s*w,z,.755,h*.56)
            if z>0.:
                l,r=(w+.51,14.) if s==1 else (-14.,-w-.51)
                yield x+l,x+r,z-2.,z+2.,46.,106.
    # The outer walls, doors and towers of the abbey are solid.
    yield (-36.,36.,204.,254.,71.,153.)
    yield (-35.,-7.1,196.61,205.,65.,132.)
    yield (7.1,35.,196.61,205.,65.,132.)
    if _COAST_GRID is None:yield (-2.,2.,-9.,-7.7,65.,83.)


# Arrange danger and landmarks in the same order as they appear on the map.
def on_span(i,x,z):
    a,b,w=SPANS[i]
    u,v=b[0]-a[0],b[2]-a[2]
    t=((x-a[0])*u+(z-a[2])*v)/(u*u+v*v)
    r=((x-a[0])*v-(z-a[2])*u)/math.hypot(u,v)
    return t,r
