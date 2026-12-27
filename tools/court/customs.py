"""Salt Mirror. A layered pass above the old east/west toll road.

Imported geometry and metres of clearance come from the second Grape survey.
No planes facing a particular camera. You can come through either arch on foot,
ride across at grade, or climb to the pressure gate and look back over the sea.
"""
from reaches import *
from geometry import grid_normal,unit,rgb,tangent
from stonework import normals
from survey import sample

LEAD='454c52'
SHELL='b7ab98'
JADE='508681'
BARE='756e61'
IRONSTONE='7e7971'

def cuts(m,kit,key,dye,mat,tile):
    """Split UVs by dominant face. Preserve tread nosings and drum ribs."""
    p,f=kit[key+'_p'],kit[key+'_f']
    tri=p[f]
    a,b,c=tri.transpose(1,0,2)
    n=unit(np.cross(b-a,c-a))
    wall=abs(n[:,1:2])<.76
    t=unit(np.cross(UP,n))
    t=np.where(wall,t,X)
    ortho=np.cross(n,t)
    # Use cylindrical UV on the drum, continuous UV between spandrel blocks.
    u=(tri*t[:,None,:]).sum(2)
    if key=='saltDrum':
        angle=np.arctan2(tri[:,:,0],tri[:,:,2])
        centre=angle[:,0:1]
        u=np.where(wall,(centre+(angle-centre+PI)%TAU-PI)*6.17,u)
    v=(tri*ortho[:,None,:]).sum(2)
    uv=np.stack((u,v),2)*m.scale/tile
    value=(.921+.109*n[:,1]+.064*np.sin(a[:,0]*.43+a[:,1]*.893+a[:,2]*.764))
    value=np.where(np.linalg.norm(n,axis=1)<.5,0.,value)
    active=value>0.
    n=n[active];t=t[active];uv=uv[active];tri=tri[active]
    rgbv=rgb(dye)[None]*value[active,None]
    m.add(tri,np.arange(3*len(n)).reshape(-1,3),np.repeat(n,3,0),uv,
          rgbv.repeat(3,0),np.repeat(t,3,0),mat=mat,depth=1.19,rough=.864)

def observer(m,kit,bounds,site,scale,breached=False):
    h,num=kit['drum_size']
    num=int(num)
    here=np.array(site)
    m.at(here,scale=scale)
    cuts(m,kit,'saltDrum','908a78',1,3.84)
    def drum(t,r,width,coat,mat=2):
        m.profile([(t-width,r-.25),(t-.461*width,r),(t,r),(t+.077,r-.31)],coat,30,tile=3.2,mat=mat)
    for t,r,w in ((2.91,6.56,.38),(h*.344,6.543,.53),(h*.742,6.38,.611),(h,6.93,.793)):
        drum(t,r,w,SHELL)
    # A polygonal collision envelope around the base and a fanned foot at each pier.
    for k in range(-4,5):
        radius=6.44*scale
        half=math.sqrt(radius**2-(radius*abs(k)/4.55)**2)
        solid(bounds,here+np.array((0.,-8.*scale,k*radius/4.5)),2.*half,scale*(h+8.),radius*.23)
    for k in range(num):
        a=(k+.5)*TAU/num
        turn=ry(a)
        p=here+turn@Z*5.914*scale
        # The face of a lancet points towards negative local Z.
        m.at(p,a+PI,scale)
        lancet(m,0.,.413*h,.0,.63,.15*h,True,k in (2,3,6,8))
        m.at(here+turn@Z*5.81*scale,a+PI,scale)
        lancet(m,0.,.812*h,0.,.361,.074*h,False,False)
        foot=ry(k*TAU/num)@Z
        point=here+foot*scale*7.47
        solid(bounds,point-UP*scale*6.,1.72*scale,scale*22.,1.79*scale)
        m.at(here,a,scale)
        if not breached or k not in (2,3,4):
            m.at(here+turn@(Z*6.43+UP*(h-.04))*scale,a,scale*.825)
            vault_panel(m,kit,4)
        m.at(here,k*TAU/num,scale)
        high=2.16 if breached and k in (3,4,5) else 6.78+.42*math.sin(k)
        pillar(m,.0,h-.16,5.96,.471,high,SHELL,False)
        if k%2==0 or not breached:
            needle(m,0.,h+high,5.96,.622,2.73+1.776*(k%5==0))
        if k in (4,6) and not breached:
            rag(m,.0,h-.417,7.052,2.74,12.29,1 if k==4 else -1,ENAMEL)
    m.at(here,scale=scale)
    m.rod((0.,h-1.,0.),(0.,h+.29,0.),4.73,STONE,30,tile=5.,mat=1)
    if not breached:
        drum(h+6.41,6.93,.62,'998670')
        # Tapered slate hood with copper seams and an open navigation crown.
        hood=[(h+6.26,6.91),(h+6.84,7.29),(h+7.,7.33),(h+8.7,6.14),
              (h+10.2,5.5),(h+13.61,4.18),(h+15.35,2.94),(h+15.95,2.79),
              (h+16.12,2.34),(h+18.33,1.94),(h+20.14,.321)]
        m.profile(hood,LEAD,30,tile=4.41,mat=8,rough=.47)
        for k in range(num):
            u=ry(k*TAU/num)@Z
            m.path([u*(r+.031)+UP*y for y,r in hood],.084,'aa925e',5,**BRONZE)
        for j in (4,6,7):
            t,r=hood[j]
            m.torus((0.,t,0.),r,.172,BRASS,n=36,k=6,**BRONZE)
        for k in range(4):
            u=ry(k*PI*.5)@Z
            m.rod(u*1.29+UP*(h+18.91),u*.78+UP*(h+23.),.143,BRASS,7,.077,**BRONZE)
        m.torus((0.,h+21.62,0.),1.016,.086,BRASS,n=24,**BRONZE)
        m.rod((0.,h+19.22,0.),(0.,h+27.8,0.),.263,'eac581',9,.02,**BRONZE)
        m.ball((0.,h+21.71,0.),(.78,1.41,.78),'ffd78a',16,mat=3,glow=4.13)
    else:
        for i in (-1.,1.):
            m.rod((i*2.6,h-.3,1.),(i*2.6,h+9.,1.),.11,ORE,6,**IRON)
            rag(m,i*2.6,h+8.9,.82,2.73,6.61,i,WINE)
    m.at()

def gatehouse(m,kit,bounds):
    x0,_,z=SALT_LENS
    span,spring,rise,depth,w,h,r=kit['portals'][0]
    y=85.6-.77-h
    # One high arch and four lower ones, carried on deep foundations.
    m.at((x0,y,z+depth*.5))
    vault_panel(m,kit,3)
    m.at()
    for sign in (-1.,1.):
        u=x0+sign*(w+span)*.25
        width=(w-span)*.5
        solid(bounds,(u,58.,z),width,26.8,depth)
        m.box((u,60.,z),(width,5.24,depth),STONE,mat=1)
    # Grape portals face south, with their actual front at local -depth.
    for s in (-1.,1.):
        m.at((x0,y,z+s*(.5*depth+.076)),0. if s<0. else PI)
        for side in (-1.,1.):
            u=side*(.5*span+.936)
            pillar(m,u,-1.,-.132,.75,spring+1.,SHELL)
            pillar(m,side*8.4,-.6,-.06,.817,h+.78,IRONSTONE,False)
            solid(bounds,m.loc((u,.0,-.28)),1.61,10.,1.46)
            if s<0.:rag(m,side*7.29,h-3.75,-1.08,1.54,8.71,side,WINE)
            for layer in (spring,h-.41):
                m.box((side*(w+span)*.25,layer,-.04),((w-span)*.5+.18,.33,.86),EDGE,mat=2)
        # An independent pointed relieving arch over the older round opening.
        arch(m,0.,spring,-.085,.5*span+.96,rise+2.38,.6,.52,SHELL,2,True)
        m.box((.0,h-1.18,-.1),(w,.587,.73),IRONSTONE,mat=11)
        m.box((.0,h-.683,-.12),(w+.18,.27,.96),EDGE,mat=2)
        rosette(m,.0,h-2.854,-.31,1.624)
        m.ball((0.,h-2.854,-.291),(.401,.401,.16),GLOW,11,mat=3,glow=1.18)
        for a in (-1.,1.):
            m.lamp((a*(span*.5+.15),8.4,-.85),288.,6.5)
            m.rod((a*(span*.5+.15),8.49,-.63),(a*(span*.5+.15),9.66,-.63),.117,BRASS,7,**BRONZE)
            m.ball((a*(span*.5+.15),8.43,-.64),(.26,.46,.24),'ffc374',10,mat=3,glow=3.41)
    m.at()
    # Side bays have clear floors and vaults, not decorative arch decals.
    for left,right,nb in ((-52.28,-28.1,2),(-25.92,x0-w*.5,1),(x0+w*.5,32.28,2)):
        scale=(right-left)/(10.71*nb)
        for i in range(nb):
            x=(left+right)*.5+(i-(nb-1.)*.5)*10.71*scale
            base=84.21-10.5*scale
            for side in (-1.,1.):
                m.at((x,base,z+side*(2.08-1.85*scale*.5)+1.85*scale*.5),0.,scale)
                vault_panel(m,kit,5)
                m.at()
                v=x+side*(10.71+6.81)*.25*scale
                width=(10.71-6.81)*.5*scale
                m.box((v,(base+54.)*.5,z),(width,base-54.+.06,4.12),BARE,mat=1)
                solid(bounds,(v,54.,z),width,30.7,4.12)
                m.box((v,base+.11,z),(width+.39,.53,4.47),SHELL,mat=2)
            m.box((x,84.53,z),(10.71*scale,.66,4.13),SHELL,mat=11)
        for sign in (-1.,1.):
            m.box(((left+right)*.5,84.82,z+sign*1.972),(right-left,.51,.65),SHELL,mat=2)
    m.at()

def walkway(m,kit,bounds):
    m.at()
    for j,(a,b,w) in enumerate(CAUSEWAY):
        m.chunk=2610+j//3
        cuts(m,kit,'flight%d'%j,'c4b9a5' if j%2 else 'ada998',0,3.244)
        # Downhill stair undersides are continuous, keeping the light out.
        start,end=np.array(a),np.array(b)
        line=end-start
        along_x=abs(line[0])>.2
        lateral=Z if along_x else X
        dist=np.linalg.norm(line)
        if dist<.1:continue
        if j in (0,2,7,10):
            for side in (-1.,1.):
                prev=None
                for k in range(math.ceil(dist/3.18)+1):
                    p=start+line*(k/math.ceil(dist/3.18))+lateral*(w-.143)*side
                    if k>0 and k<math.ceil(dist/3.18):
                        tall=.79+.38*math.sin(k*8.67+j)
                        m.box(p+UP*(tall*.5-.031),(.366,tall+.14,.379),SHELL,mat=1)
                        m.box(p+UP*tall,(.47,.14,.479),SHELL,mat=2)
                        # Loose chains, broken at turns and over fallen blocks.
                        if prev is not None and k%6:
                            m.path([prev+(p+UP*(tall-.061)-prev)*t-UP*.43*math.sin(PI*t) for t in np.linspace(0.,1.,8)],
                                   .038,STEEL,n=5,**IRON)
                        prev=p+UP*(tall-.061)
                        solid(bounds,p,.32,tall,.32)
                # Gilded nosing highlights the grade from below.
                q=side*lateral*(w-.09)-UP*.694
                m.rod(start+q,end+q,.184,SHELL,7,tile=2.93,mat=2)
            steps=math.ceil(dist/.96)
            for k in range(steps):
                p=start+line*(k+.5)/steps
                span=(abs(line[0])+abs(line[2]))/steps+.084
                dims=(span,1.36,2*w-.42) if along_x else (2*w-.42,1.36,span)
                m.box(p-UP*1.061,dims,BARE,mat=1)
                # Keep the highest corner below the sloped tread at BOTH ends.
                top=p[1]-.34
                bounds.append((p[0]-dims[0]*.47,p[0]+dims[0]*.47,p[2]-dims[2]*.47,p[2]+dims[2]*.47,top-1.385,top))
        if j in (4,5):
            # Slight gaps and individually weathered limestone caps over the sea.
            for side in (-1.,1.):
                for k in range(1,int(dist/1.21)):
                    t=(k+.13)/math.floor(dist/1.21)
                    x,y,z=start+t*line+lateral*(w-.207)*side
                    if abs(x-SALT_LENS[0])<=2.31 or (side>0 and (x<-47.21 or x>27.26)):continue
                    if (k+j+side)%9 in (1,2):continue
                    rise=.497+.31*math.cos(k*.23+side)+.235*(k%4==0)
                    m.box((x,y+rise*.5-.107,z),(1.17,rise+.21,.438),IRONSTONE,rz(.055*math.sin(x)),mat=1)
                    m.box((x,y+rise,z),(1.19,.151,.524),EDGE,rz(.055*math.sin(x)),mat=2)
                    solid(bounds,(x,y,z),1.13,rise,.391)
    # Return walls stop well before the actual cross-roads. There is a vaulted
    # passage under each landing, centred on the old vineyard and fan roads.
    m.chunk=2615
    for x,z,turn,h in ((-50.,-566.73,PI/2,62.1),(30.,-572.,PI/2,63.27)):
        m.at((x+1.853,h-.22,z),turn,1.014)
        vault_panel(m,kit,5)
        m.at((x,h-.22,z),turn,1.014)
        vault_panel(m,kit,5)
        m.at()
        for s in (-1.,1.):
            u=z+4.425*s
            y=parapet_height(x,u,92.)
            m.box((x,(y+57.)*.5-1.047,u),(3.73,y-57.,1.51),STONE,mat=1)
            solid(bounds,(x,55.,u),3.73,y-56.06,1.51)
            m.box((x,y-2.27,u),(4.1,.852,2.63),SHELL,mat=2)
            m.box((x,h+9.51,u),(3.92,.325,2.177),EDGE,mat=2)
        m.box((x,(h+10.3+parapet_height(x,z,95.)-1.78)*.5,z),
              (3.51,max(.54,parapet_height(x,z,95.)-1.58-h-10.3),8.831),STONE,mat=11)
    for x,z in ((-50.,-553.),(-50.,-583.),(-50.,-589.),(-43.,-553.),(-35.,-553.),(-30.,-553.),
                (30.,-547.),(30.,-555.),(30.,-562.),(30.,-583.),(30.,-589.),(21.,-547.),(14.,-547.),(9.,-547.)):
        y=parapet_height(x,z,91.)
        if y<0.:continue
        a=heath_height(x,z)-2.42
        b=y-1.11
        m.box((x,(a+b)*.5,z),(3.12,b-a,3.19),'857a6b',mat=1)
        m.box((x,b-.72,z),(3.87,.6,3.84),SHELL,mat=2)
        solid(bounds,(x,a,z),3.12,b-a,3.19)
    # Two warning lights at the break, deliberately no invisible floor.
    for x in (-29.4,-24.93):
        for side in (-1.,1.):
            z=-592.+side*1.982
            m.rod((x,85.44,z),(x,86.77,z),.107,STEEL,6,**IRON)
            m.ball((x,86.732,z),(.157,.311,.157),AMBER,9,mat=3,glow=4.563)
    for i,x,z in ((0,-23.8,-553.),(1,3.23,-547.)):
        y=heath_height(x,z)
        for s in (-1.,1.):
            m.at((x,y,z+s*2.56),PI*.5*(1.-2*i))
            pillar(m,.0,-.66,.0,.38,3.11,SHELL)
            m.torus((.0,3.04,.0),.486,.095,BRASS,rx(PI*.5),24,**BRONZE)
            m.ball((.0,3.04,.0),(.198,.198,.162),GLOW,11,glow=3.12,mat=3)
            if s>0:rag(m,.0,2.716,-.361,.72,1.81,1.,ENAMEL)
            solid(bounds,m.loc((0.,-.7,.0)),.69,3.83,.68)
    m.at()

def mirror(m,bounds):
    m.chunk=2619
    x,y,z=SALT_LENS
    # Two bearing cups take a perforated bronze lens. Stand clear of the central lane.
    home=np.array((x,y,z-1.69))
    m.at(home)
    for s in (-1.,1.):
        k=1.981*s
        pillar(m,k,.0,.0,.285,2.846,SHELL)
        m.rod((k,2.84,0.),(k,3.041,.0),.247,JADE,10,**BRONZE)
        m.rod((k,2.88,0.),(k*.823,2.88,.0),.146,BRASS,11,**BRONZE)
        solid(bounds,home+(k,.0,.0),.614,3.12,.614)
    m.at(joint=462)
    face=rx(PI*.5)
    for r,dye,w in ((1.762,LEAD,.168),(1.585,BRASS,.083),(1.407,JADE,.034),(.472,BRASS,.108)):
        m.torus((0.,0.,0.),r,w,dye,face,48,8,**BRONZE)
    for j in range(16):
        vec=rz(j*TAU/16.)@UP
        m.rod(vec*.51,vec*1.58,.036,BRASS,6,.073,**BRONZE)
        m.rod(vec*.776,vec*(1.31 if j%2 else 1.49),.135,JADE,5,.02,**BRONZE)
    m.ball((.0,.0,.0),(.426,.426,.233),'87cfc2',20,mat=3,metal=.47,rough=.21,glow=.871)
    m.at(joint=464)
    m.torus((0.,.0,.0),.43,.019,'fff6ba',face,32,6,mat=3,glow=5.)
    m.ball((.0,.0,.0),(.378,.378,.271),'fff0b8',24,mat=3,glow=6.6)
    # The portcullis travels vertically within the masonry shoes.
    x,y,z=SALT_DOOR
    m.at((x,y,z))
    for s in (-1.,1.):
        pillar(m,s*2.461,-1.45,0.,.491,7.41,STONE)
        needle(m,s*2.461,6.,.0,.575,2.14)
        solid(bounds,(x+s*2.461,y-2.,z),.98,8.,1.06)
    arch(m,.0,3.417,.0,2.421,2.26,.548,.77,SHELL)
    m.box((.0,3.27,.0),(5.32,.36,.947),DARK,mat=1)
    m.at(joint=463)
    for j in range(-5,6):
        k=j*.393
        m.rod((k,-.63,.0),(k,3.33,.0),.05,STEEL,7,**IRON)
        m.rod((k,-.931,.0),(k,-.31,.0),.018,BRASS,6,.118,**BRONZE)
    for t in (-.211,.649,1.914,2.551,3.32):
        m.box((0.,t,.0),(4.63,.134,.157),STEEL,**IRON)
    m.torus((0.,1.27,-.135),.646,.075,BRASS,face,22,**BRONZE)
    m.at()

def drowned_ridges(m,kit):
    # Lower, weathered rock toes at the mouths of four fjords. Upper ridges are
    # in Archipelago. Vary the runout of each scree cone independently.
    for j,(x,z,az,sx,sy,sz) in enumerate((
        (-428.,337.,1.083,1.47,1.271,1.184),(362.,391.,.938,1.53,.876,1.175),
        (-718.,-213.,.137,1.6,1.177,1.912),(696.,-168.,.057,1.671,1.476,1.628),
        (279.,-1064.,1.713,1.771,1.472,1.36),(-227.,-1051.,1.315,1.88,1.24,1.435))):
        m.chunk=2640+j
        m.at((x,-2.,z),az)
        p=kit['bed%d'%(j%3)]
        v=p[:,:,:3]*np.array((sx,sy*.871,sz))
        n,t=grid_normal(v)
        joint,gully,talus=p[:,:,3:].transpose(2,0,1)
        q=(((v[:,:,1]+18.)/(sy*72.))).clip(.0,1.)
        tint=(.73+.214*q-.43*joint-.33*gully+.243*talus).clip(.35,1.1)[:,:,None]*rgb('637072')
        tint+=np.clip((q-.51)*5.,0.,1.)[:,:,None]*np.clip((n[:,:,1:2]-.49)*1.93,0.,1.)*rgb('7a7a6c')
        uv=np.stack((v[:,:,2]+v[:,:,0]*.428,v[:,:,1]+v[:,:,0]*.374),2)/9.99
        m.sheet(v,tint.reshape(-1,3),uv=uv,normal=n,mat=113,depth=1.41)
    m.at()

def flint(m,kit,bounds,terrain):
    # Outcrops along the high windward shoulders. Keep the old path widths
    # and reject rocks that would trap an enemy, cover an item or block a step.
    rng=np.random.default_rng(71562)
    rows=[]
    for j,(x,z,angle,scale,length) in enumerate((
        (-37.,-679.,-.53,1.8,73.),(52.,-664.,.211,3.43,79.),(-52.,-630.,-1.,3.22,67.),
        (89.,-613.,.61,4.42,81.),(-91.,-599.,.28,4.93,69.),
        (-171.,-572.,.071,7.67,85.),(-207.,-406.,-.747,6.1,96.),
        (-335.,-486.,.211,7.44,113.),(-351.,-222.,1.461,4.7,61.),
        (134.,-677.,-1.03,6.38,105.),(217.,-588.,.592,7.8,137.),
        (339.,-441.,-.505,6.8,89.),(278.,-215.,.619,8.1,118.),(-164.,-159.,.91,5.2,82.))):
        for i in range(15):
            t=rng.uniform(-.5,.5)
            r=scale*(1.-1.75*abs(t))*rng.uniform(.45,1.28)
            u=x+length*t*math.sin(angle)+rng.normal()*scale*.7
            v=z+length*t*math.cos(angle)+rng.normal()*scale*.545
            if abs(u)<62. and -608.<v< -538.:continue
            if (u-18.)**2+(v+679.)**2<167.:continue
            rows.append((u,v,r,angle+rng.uniform(-.42,.42),j))
    u,v,r,angles,ids=np.array(rows).T
    heights=sample(terrain['height'],u,v)
    ok=((sample(terrain['road'],u,v)>r*1.59+4.61)&(sample(terrain['slab'],u,v)>r*1.5+5.)&
        (heights>19.)&(r>.687))
    for x,y,z in RELIC_SITES+HEARTHS+COAST_NODES:ok&=np.hypot(u-x,v-z)>r*1.73+15.
    for x,z,w,d,*_ in WILD_FOES:ok&=np.hypot(u-x,v-z)>r*1.53+max(w,d)+4.
    count=0
    for i in np.flatnonzero(ok):
        h=heights[i]
        j=int(ids[i]);s=r[i];a=angles[i]
        k=i%3+(3 if (i%4!=1 and s>1.37) else 0)
        m.chunk=2660+j
        pos=(u[i],h-(.53 if k>=3 else .182)*s,v[i])
        m.at(pos,ry(a)@rz(-.341+.228*math.sin(j)*math.cos(i))@rx(.182*math.cos(i)),s)
        key='talus%d'%k
        weathered(m,kit,key,'9e9789' if j%2 else '978e79',113,max(.486,s*.628))
        # Intersecting prisms approximate the tapered, weathered shoulders.
        p=m.loc(kit[key+'_p'])
        half=1.39*s
        solid(bounds,(u[i],h-2.5*s,v[i]),half,2.5*s+max(.13,p[:,1].max()-h)*.94,half)
        count+=1
    print('Screen survey / 21 islands, 6 foreshores, outcrops',count,flush=True)
    m.at()

def customs(m,root,bounds,terrain):
    with np.load(root/'Salt.npz',allow_pickle=False) as data:
        kit={k:data[k] for k in data.files}
    m.zone=1
    m.chunk=2600
    gatehouse(m,kit,bounds)
    from foreshore import detail_pass
    detail_pass(m,kit,bounds,terrain)
    m.chunk=2601
    observer(m,kit,bounds,(-43.21,72.81,-603.61),.854)
    m.chunk=2602
    observer(m,kit,bounds,(24.6,69.34,-602.87),.863,True)
    walkway(m,kit,bounds)
    mirror(m,bounds)
    drowned_ridges(m,kit)
    flint(m,kit,bounds,terrain)
    m.at()
    m.chunk=0
