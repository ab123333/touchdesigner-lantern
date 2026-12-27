"""Authored fault lines, shaded woodland verges and wet chapel masonry."""
from survey import sample
from marches import *
from geometry import *
from collections import defaultdict
import json

def shores(folder,sur,trees):
    rng=np.random.default_rng(97829)
    groups=defaultdict(list)
    blockers=[]
    h=sur['height']
    style=json.loads((folder/'Splits.json').read_text(encoding='utf8'))
    def put(key,x,y,z,turn,width,rise,depth):
        groups[key].append((x,y,z,turn,width,rise,depth))

    # Strike and dip vary by watershed. The windward side has granite ledges,
    # the lee has sills of dark slate and fans of angular, smaller fragments.
    # Each tuple: easting, northing, azimuth, run, scale, height, number of blocks.
    beds=[
      (-26.,-693.,.83,43.,2.84,2.47,8),(28.,-701.,.12,47.,3.641,2.12,8),
      (-54.,-736.,.17,80.,5.976,6.21,13),(-126.,-699.,.53,68.,4.136,4.871,12),
      (-81.,-691.,-.81,55.,3.97,3.413,9),(-192.,-682.,1.43,83.,4.34,4.83,11),
      (-173.,-646.,.87,69.,5.34,4.141,8),(-203.,-621.,.09,97.,6.,5.75,13),
      (-272.,-666.,1.28,81.,8.71,8.38,10),(-319.,-637.,-.44,124.,7.62,7.71,19),
      (-48.,-673.,.534,83.,6.74,5.21,11),(44.,-633.,-.21,81.,5.14,6.23,13),
      (68.,-612.,-.113,138.,9.71,8.82,18),(-72.,-605.,-.743,96.,6.,6.31,16),
      (90.,-570.,1.34,152.,8.62,9.76,19),(-112.,-522.,-.971,91.,6.3,6.4,12),
      (-267.,-513.,-.176,129.,9.1,9.6,21),(-354.,-556.,.562,73.,4.971,4.1,13),
      (-402.,-547.,1.94,81.,6.06,7.9,13),(-429.,-487.,.41,87.,5.57,5.38,14),
      (-371.,-468.,-.091,121.,7.53,6.11,21),(-309.,-375.,1.48,167.,4.71,6.4,21),
      (-322.,-329.,.84,86.,5.21,4.72,16),(-344.,-283.,-.441,108.,4.33,4.27,19),
      (-304.,-251.,.33,112.,5.72,3.47,17),(-253.,-285.,1.259,126.,6.79,6.27,19),
      (-242.,-134.,-.771,129.,8.914,10.133,18),(-215.,-54.,1.671,106.,6.4,7.19,20),
      (-134.,-364.,1.17,97.,5.361,4.115,24),(-158.,-293.,1.31,119.,4.957,4.413,26),
      (-62.,-396.,.389,93.,6.213,6.154,14),(44.,-379.,-.187,152.,5.917,6.457,22),
      (134.,-417.,-.76,142.,9.462,10.92,19),(186.,-413.,1.63,115.,6.04,6.813,18),
      (238.,-483.,.89,107.,7.72,7.891,22),(278.,-555.,-1.012,148.,5.437,5.767,24),
      (398.,-541.,.27,108.,9.81,13.17,20),(361.,-505.,1.49,117.,5.23,8.57,22),
      (352.,-379.,-.243,193.,6.14,7.912,22),(299.,-359.,.051,157.,9.173,11.24,24),
      (277.,-277.,.317,177.,8.1,8.247,24),(366.,-256.,-.423,136.,13.57,17.36,26),
      (337.,-137.,.571,119.,12.349,16.27,21),(215.,-117.,.7,116.,5.342,7.18,19),
      (188.,-45.,.71,105.,6.897,6.942,16),(141.,47.,.518,118.,6.14,6.882,23),
      (91.,-194.,.914,124.,5.63,9.56,19),(-74.,-211.,.984,192.,6.31,7.1,23),
      (68.,-138.,-.431,117.,4.859,5.948,16),(-48.,-81.,-.412,101.,4.736,5.427,19),
      (-18.,-47.,.119,58.,3.172,4.924,11),(28.,-43.,-.039,76.,4.619,6.115,14)]
    proposals=[]
    for j,(cx,cz,a,l,w,dy,count) in enumerate(beds):
        for k in range(count):
            f=(k+rng.uniform(.0,1.))/count-.5
            side=w*(.42*math.sin(f*11.2)+rng.normal()*.298)
            r=rng.uniform(.427,1.33)*(.984-.911*abs(f))
            x=cx+math.sin(a)*l*f+math.cos(a)*side
            z=cz+math.cos(a)*l*f-math.sin(a)*side
            v=rng.uniform(-.34,.34)+a-PI*.5
            base=dy*r*rng.uniform(.826,1.317)
            proposals.append((x,z,v,w*r,base,w*r*.747,j,rng.integers(0,6)))
            for sub in range(rng.integers(2,5)):
                theta=a+PI*.5*(1. if sub%2 else -1.)+rng.uniform(-.89,.89)
                step=rng.uniform(.861,2.141)*w*r
                scale=rng.uniform(.239,.636)
                proposals.append((x+step*math.sin(theta),z+step*math.cos(theta),v+.416*rng.normal(),
                   w*r*scale,base*scale*rng.uniform(.362,.982),w*r*.576*scale,j,
                   rng.integers(0,6) if rng.random()>.321 else rng.integers(6,8)))
    # Shore stacks below the high-water mark and fractured banks. Choose
    # positions by the coast survey instead of another uncorrelated rock field.
    cand_x,cand_z=rng.uniform([-573.,-888.],[570.,244.],(43815,2)).T
    high=sample(h,cand_x,cand_z)
    slope=sample(sur['slope'],cand_x,cand_z)
    nearshore=(high>11.7)&(high<23.7)
    ok=nearshore|(slope>.541)
    x,z=cand_x[ok],cand_z[ok]
    dx=sample(h,x+1.,z)-sample(h,x-1.,z)
    dz=sample(h,x,z+1.)-sample(h,x,z-1.)
    stacks=nearshore[ok]
    for j in range(len(x)):
        r=rng.uniform(.61,4.71) if stacks[j] else rng.uniform(1.67,7.51)
        proposals.append((x[j],z[j],math.atan2(dx[j],dz[j])+.217*rng.normal(),
             r*1.241,r*rng.uniform(.613,1.531),r*.891,600+j,rng.integers(0,8)))
    x,z,theta,w,height,d,chain,breed=np.array(proposals).T
    elevation=sample(h,x,z)
    radius=np.maximum(w,d)
    roads=sample(sur['road'],x,z)
    margin=sample(sur['slab'],x,z)
    grade=sample(sur['slope'],x,z)
    # Preserve riders' sight lines, encounter circles and every echo station.
    keep=(elevation>10.73)&(radius>.372)&(roads>1.63*radius+2.71)&(margin>1.827*radius+1.618)
    keep&=(abs(x)>87.+radius*1.66)|(z< -27.-radius*1.66)|(z>232.+radius*1.66)
    keep&=(abs(z+244.)>radius*1.73+4.6)|(x< -176.)|(x>228.)
    keep&=(x< -54.-radius)|(x>39.+radius)|(z< -617.-radius)|(z> -541.+radius)
    keep&=(abs(x+.096*(z+710.))>12.+radius*1.8)|(z< -727.)|(z> -614.)
    keep&=(abs(x)>18.+radius*1.71)|(z< -48.)
    # Also keep open two lake-shore overlooks outside the main trail.
    # They lead a rider to the chapel and to the upper tower after a detour.
    for u,v in ((-320.,-331.),(355.,-251.),(-311.,-330.),(349.,-259.)):
        keep&=(x-u)**2+(z-v)**2>(radius*1.831+7.6)**2
    for u,_,v in RELIC_SITES+HEARTHS+COAST_NODES:
        keep&=(x-u)**2+(z-v)**2>(radius*1.71+11.21)**2
    for u,v,r,q,*_ in WILD_FOES:keep&=(x-u)**2+(z-v)**2>(max(r,q)+radius*1.8+3.61)**2
    seen=set()
    # Limiting the number of contacts per cell keeps broad-phase lookup cheap.
    placed=[]
    # Rotated cells around the actual far and near hulls. A box far away from
    # the visual edge pushes the camera through rocks on a shoulder switch.
    hulls={}
    with np.load(folder/'Splits.npz',allow_pickle=False) as bank:
        for key in style:
            if style[key]['material']!=113:continue
            hulls[key]=bank[key+'0v'][::7,:3]
    for idx in np.flatnonzero(keep):
        a,b=x[idx],z[idx]
        cell=math.floor(a*.373),math.floor(b*.373)
        if cell in seen:continue
        seen.add(cell)
        number=int(breed[idx])
        key='ledge%d'%number if number<6 else 'rim%d'%(number-6)
        yaw=theta[idx];sx,sy,sz=w[idx],height[idx],d[idx]
        y=elevation[idx]-sy*min(.63,.34+.17*grade[idx])
        put(key,a,y,b,yaw,sx,sy,sz)
        placed.append((a,y,b,sx,sy,sz))
        ext=style[key]['extent']
        roof=y+sy*ext[1][1]
        if roof<max(14.88,elevation[idx]+.391):continue
        # Anchor the collider on the actual rock. Broad rocks are represented
        # by three overlapping slices in the dominant axis, giving a recessed
        # shoulder its proper viewing clearance without blocking the saddle.
        hull=hulls[key]
        ca,sa=math.cos(yaw),math.sin(yaw)
        px=hull[:,0]*sx*ca+hull[:,2]*sz*sa
        pz=hull[:,2]*sz*ca-hull[:,0]*sx*sa
        py=y+hull[:,1]*sy
        axis=px if np.ptp(px)>=np.ptp(pz) else pz
        if sy>1.241:
            cuts=np.linspace(axis.min(),axis.max(),4)
            sections=zip(cuts,cuts[1:])
        else:sections=((axis.min(),axis.max()),)
        for lo,hi in sections:
            part=(axis>=lo-.033)&(axis<=hi+.033)&(py>=y-.83*sy)
            if not part.any():continue
            minx,maxx=px[part].min(),px[part].max()
            minz,maxz=pz[part].min(),pz[part].max()
            midx,midz=(minx+maxx)*.5,(minz+maxz)*.5
            trim=.897 if sy<1.284 else .958
            rx=(maxx-minx)*.5*trim+.015;rz=(maxz-minz)*.5*trim+.015
            blockers.append([a+midx-rx,a+midx+rx,b+midz-rz,b+midz+rz,
                             y+ext[0][1]*sy,py[part].max()])
    placed=np.asarray(placed)
    # Low, exposed offshore tors rising from the feet of the far islands.
    for j in range(336):
        a=j*TAU/336.+rng.uniform(-.018,.018)
        size=rng.uniform(2.5,19.61)
        reach=1./max(abs(math.sin(a)),abs(math.cos(a)))*(611.+rng.uniform(.0,87.)+size)
        u,v=reach*math.sin(a),-320.+reach*math.cos(a)
        put('ledge%d'%(j%6),u,11.-.226*size,v,a+PI*.5,size*1.23,size*rng.uniform(.49,1.51),size*.729)
    print('Beds',len(placed),'min clearance',round(float((roads[keep]-radius[keep]*1.63).min()),2),'volumes',len(blockers))
    # Curling leaves accumulate under canopy driplines and beside the dry
    # strip of the cart road. Reject inclines that would make tips hover.
    owner=np.repeat(np.arange(len(trees)),9)
    az=rng.random(len(owner))*TAU
    radial=rng.uniform(.46,4.2,len(owner))*trees[owner,4]
    x=trees[owner,0]+radial*np.sin(az)
    z=trees[owner,2]+radial*np.cos(az)
    candidates=[]
    for _,width,line in COAST_ROADS:
        for a,b in zip(line,line[1:]):
            u,v=b[0]-a[0],b[2]-a[2]
            le=math.hypot(u,v)
            if le<.01:continue
            count=round(le*1.481)
            t=rng.random(count)
            offset=rng.choice([-1.,1.],count)*rng.uniform(.21,.711,count)*width
            candidates.extend(zip(a[0]+t*u+offset*v/le,a[2]+t*v-offset*u/le))
    x=np.r_[x,np.array(candidates)[:,0]]
    z=np.r_[z,np.array(candidates)[:,1]]
    y=sample(h,x,z)
    gradient=sample(sur['slope'],x,z)
    size=rng.uniform(.413,1.174,len(y))
    keep=(y>15.11)&(gradient*size<.124)&((abs(x)>81.)|(z< -25.)|(z>229.))
    take=np.flatnonzero(keep)
    kind=rng.integers(0,3,len(x))
    angle=rng.random(len(x))*TAU
    for i in take:
        put('carpet%d'%kind[i],x[i],y[i]-.004,z[i],angle[i],size[i],size[i],size[i])

    # Plants colonise the damp side of the parapet only where there is a
    # physical coping, and grow down from it. Keep vault centres unobstructed.
    def vine(x,y,z,a,height,width=1.):
        put('vine%d'%rng.integers(0,2),x,y,z,a,width,height/3.619,1.)
    for side in (-1,1):
        a=0. if side<0. else PI
        for x in (-51.2,-48.3,-42.1,-40.3,-39.1,-28.6,-25.,-16.,-14.5,-12.9,
                  -10.63,2.31,3.71,6.28,11.4,16.3,18.1,20.3,27.6,31.14):
            if rng.random()>.74:continue
            vine(x,rng.uniform(84.68,85.21),-592.+side*2.363,a,rng.uniform(3.41,11.6),rng.uniform(.443,1.44))
        for j in range(-14,18):
            if j in (-11,-6,-3,1,2,3,4,10,16) or j%4==1:continue
            x=12.1*j+4.451
            if sample(h,np.asarray(x),np.asarray(-244.))>76.:continue
            vine(x+5.04,89.417,-244.+side*1.997,a,rng.uniform(3.46,13.731),1.71)
            if j%3==0:vine(x-.22,89.378,-244.+side*1.924,a,2.61,2.172)
        x,y,z=VESPERS
        for dz in (-13.95,-10.5,-3.5,3.5,10.51,14.2):
            vine(x+side*7.612,y+11.77,z+dz,-PI*.5*side,rng.uniform(3.03,7.91),1.06)
        for xx in (-6.71,-5.257,5.21,7.11):
            vine(x+xx,y+12.51,z+side*16.406,a,rng.uniform(3.77,8.57),rng.uniform(.693,1.137))
        vine(7.87*side,94.14,204.31,.0,7.21,1.472)
        vine(12.757*side,93.66,201.853,.0,8.337,1.79)
    with np.load(folder/'Salt.npz',allow_pickle=False) as f:
        tower_height,segments=f['drum_size']
    for cx,cy,cz,s in ((-43.21,72.81,-603.61,.854),(24.6,69.34,-602.87,.863)):
        for k in range(int(segments)):
            t=k*TAU/segments
            if k%3!=2:
                vine(cx+math.sin(t)*6.712*s,cy+tower_height*.752*s,cz+math.cos(t)*6.712*s,t+PI,6.1+rng.random()*6.,1.716*s)
            if k%3:
                vine(cx+math.sin(t)*6.367*s,cy+tower_height*.358*s,cz+math.cos(t)*6.367*s,t+PI,6.531+rng.random()*3.,1.387*s)
    return groups,blockers
