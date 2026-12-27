"""Costume hinges, ground inlays, projectile paths and the chime HUD.
All meters, rotations and warmup times come from duels.py. Camera-only
packets may read a pose repeatedly without ticking the combat clock.
"""

def _vow_gear(d,f,slot,clock,set_pose):
    v=f.duel
    live=1.-_cease(f.phase01/.782) if f.action=='dead' else 1.
    if live<=.0:return
    n=560 if slot==10 else 152+slot*24
    chest=d[n+1]
    centre=chest[:,3]
    r=chest[:,:3].astype('d')
    if float(r[:,0]@r[:,0])<.21:return
    cast=.0
    if v.spell:
        if f.action=='windup':cast=_cease(f.phase01/.741)
        elif f.action=='attack':cast=1.-_cease(f.phase01)
    rise=v.rise
    breath=math.sin(clock*2.368)
    break_pose=math.sin(math.pi*f.phase01) if f.action=='hurt' else .0
    if v.role==REGENT:
        # A folded brass reliquary opens from three separate pins per side.
        socket=np.array([.0,.304,-.334])
        set_pose(81,centre+r@socket,r*live)
        if rise>.006:
            for j in range(6):
                group=j%3
                s=-1. if j<3 else 1.
                advance=_cease((v.age-.186*group)/1.18)
                if advance<.008:continue
                hinge=socket+np.array([s*(.191+.089*group),.082-.12*group,-.053-.095*group])
                fold=.287+.487*group+.078*math.sin(clock*1.83+.613*group)-.27*break_pose
                spread=.265+(fold+.217+.138*cast)*advance
                bank=-.94+.686*advance+.067*breath
                a=_cy(s*(.167+.041*group))@_cz(-s*spread)@_cx(bank)
                set_pose(75+j,centre+r@hinge,r@a*(live*advance))
            # Lit filaments grow towards the crown from the same wheel.
            set_pose(82,centre+r@socket,r@_cz(.163*clock+.99*rise)*(live*rise))
    elif v.role==EATER:
        # The missing arc of the eclipse continuously precesses. The rocks
        # remain in world gravity when the host's spine bows to the sickle.
        seat=centre+r@np.array([.0,.531,-.554])
        if rise>.002:
            basis=_cy(f.heading)@_cx(-.219+.127*breath)
            set_pose(83,seat,basis@_cz(.48*clock+1.84*cast)*live*rise)
            for j in range(4):
                a=clock*(.704 if j%2 else .983)+math.pi*(j*.5)+.628*cast
                p=seat+rise*basis@np.array(((1.844+.44*cast)*math.sin(a),
                     .404+1.41*math.cos(a),.633*math.sin(a*3.)-.07))
                rot=basis@_cy(a*2.)@_cx(a*1.41)@_cz(j*1.19)
                set_pose(84+j,p,rot*((1.+.074*breath)*rise*live))
    else:
        # The foundry shells pivot on their trunnions. Keep the vent slots
        # tied to the cuirass during the smith's low follow-through.
        if rise>.002:
            center=centre+r@np.array((.0,.41,-.617))
            set_pose(88,center,r*rise*live)
            for i,s in enumerate((-1.,1.)):
                seat=center+r@np.array((s*.419,.0,.133))
                bank=.157+.411*rise+.353*cast-.184*break_pose
                set_pose(89+i,seat,r@_cz(-s*(bank+.058*breath))@_cx(-.178)*rise*live)
    # Glowing fullers follow the actual hand rotation, with an icy change
    # in the answer window. They do not replace the swing with a projected arc.
    weapon=d[n+15]
    if v.active and f.action in ('attack','windup','recover') and not v.spell:
        t=f.phase01
        power=(_cease((t-.252)/.748) if f.action=='windup' else
               1.-.63*_cease((t-.42)/.58) if f.action=='attack' else .37*(1.-_cease(t/.274)))
        if power>.006:
            set_pose(115+v.role,weapon[:,3],weapon[:,:3]@np.diag((power,1.,power)))


def _vow_omens(f,set_pose,d,clock):
    v=f.duel
    brightest=.0
    for o in v.prepared+v.bursts:
        n=o.slot
        t=o.clock
        left=1.-_cease((t-.093)/(o.span-.093))
        wake=_cease(o.warning/.194)
        if left<.012:continue
        p=np.array([o.x,o.y+.068,o.z])
        if o.kind in (REGENT,SMITH):
            if o.kind==REGENT:p[1]+=.042
            rot=_cy(o.angle)@_cx(-math.atan(o.slope))
            L=o.length*math.hypot(1.,o.slope)
            pin=91+n if o.kind==REGENT else 107+n
            if t<.153:set_pose(pin,p,rot@np.diag((o.radius,.182+.818*wake,L)))
            if o.kind==REGENT:
                # Suspended spears, then a rain of gilded points. Do not
                # compress the blade with the ground or grow past the mark.
                a=_cease((t+.357)/.357)
                high=.149+2.78*(1.-a)-.068*_cease(t/.16)
                # Keep heraldry to the inner half of a lane. A point at
                # the far tip of a long lane could touch the player's lens.
                appear=left*(.16+.84*_cease((t+.48)/.48))
                set_pose(96+n,p+np.array([0.,high,.0]),rot@np.diag((o.radius*appear,
                         left*(.43+.57*a),min(4.882,L))))
            else:
                high=(.017+.082*o.warning if t<0. else (.79+.837*math.sin(math.pi*_cease((t+.123)/.52)))*left)
                set_pose(110+n,p,rot@np.diag((o.radius,max(.009,high),L)))
            center=p+rot[:,2]*(L*.335)
        elif o.kind==EATER:
            spin=.61*clock+o.angle+o.warning*1.224
            if t<.144:set_pose(101+n,p,_cy(spin)@np.diag((o.radius,.231+.77*wake,o.radius)))
            # The centre of a falling body is radially inset from the rim.
            # Its lowest outcrop reaches the target on the damage tick.
            u=1.-_cease((t+.681)/.681)
            r=left*(.242+.758*wake)
            center=p+np.array((u*math.sin(o.angle)*1.1,.71+u*5.79-.59*_cease(t/.42),u*math.cos(o.angle)*.67))
            set_pose(104+n,center,_cy(spin*1.17)@_cx(t*2.07)@_cz(-.72)*r)
        else:
            radius=max(.083,o.wave)
            set_pose(113+n,p,_cy(clock*.28)@np.diag((radius,.71+left*.29,radius)))
            center=p
        power=41.*o.warning*left+88.*max(0.,1.-abs(t)/.218)
        if power>brightest:
            brightest=power
            d[143,1]=center[0],center[1]+.56,center[2],power


def show_vows(g,d,set_pose,portrait=False):
    # Rows mapped by the original foundry for its legacy rig must be empty
    # in this renderer, also on scene entry, retreat, defeat and retry.
    d[75:120]=.0
    f=g.duelling
    if not g.coast_live:return
    show_tribunal(g,set_pose)
    for actor,slot in zip(g.titans,(1,10,9)):
        if (actor is g.cellar[0][4])==g.outside:continue
        if abs(g.y-actor.y)>26. or math.hypot(g.x-actor.x,g.z-actor.z)>45.:continue
        _vow_gear(d,actor,slot,g.clock,set_pose)
    if f is None or not f.alive or not g.alive:return
    v=f.duel
    if not v.active or f not in g.foes:return
    waiting=bool(f.action=='windup' and v.great and not v.spent and v.can_echo and f.phase01<=.885)
    d[557,0]=v.role,float(v.second),float(waiting),v.intro
    d[557,1]=f.phase01,v.open,v.echo,v.breaking
    d[557,2]=v.spent,v.can_echo,len(v.bursts),len(v.prepared)
    if not portrait:
        # Release some room under the shoulders for reading the fan.
        d[143,0,1]+=min(4.17,g.lock_mix*(1.328+2.86*v.rise))
    _vow_omens(f,set_pose,d,g.clock)
    if waiting or v.echo>.0:
        if waiting:
            t=f.phase01
            size=1.14+1.211*(1.-_cease(t/.885))
            strength=.268+.732*_cease(t/.41)
        else:
            t=1.-v.echo/1.284
            size=1.137+3.114*_cease(t)
            strength=(1.-t)**2
        frame=_cy(math.atan2(g.x-f.x,g.z-f.z))@_cz(t*1.93)
        if strength>.008:
            set_pose(115,(f.x,f.y+2.04,f.z),frame@np.diag((size,size,strength)))
        if v.echo>.07:
            set_pose(119,(f.x,f.y+1.84,f.z),frame*(.41+t*2.653))
            d[143,1]=f.x,f.y+1.43,f.z,141.*strength
    if not portrait:
        # Only a brief strike impulse. This never modifies player aim or
        # accumulates on repeated draw calls for a single game tick.
        impact=0.
        for o in v.bursts:
            if .0<=o.clock<.251:impact=max(impact,1.-o.clock/.251)
        if v.echo>1.:impact=max(impact,(v.echo-1.)/.284)
        if impact>.0:d[28,0,1]+=.052*impact*math.sin(g.clock*59.)

def show_tribunal(g,set_pose):
    # Initiative is visible in the architecture too. Killing a guardian
    # releases its mechanism. These movements never move the actual door.
    t=g.clock
    if g.outside:
        king=g.boss
        phase=king.duel.rise
        lift=_cease(g.rise)
        set_pose(144,(.0,88.29+2.986*lift,195.447),
                 _cz((-1.+lift)*.093*math.sin(t*.72)+1.254*phase*(1.-lift)+math.pi*lift))
        eater=g.star
        strength=1. if eater.alive else 1.-_cease(eater.phase01)
        if strength>.001:
            for i in range(2):
                s=float(i*2-1)
                height=13.52+.581*math.sin(t*.585)+1.63*eater.duel.rise
                r=_cz(.436*s)@_cx(.641+s*.418+.177*math.sin(t*.39))@_cy(t*(.18*s-.064))
                set_pose(145+i,(STARFALL[0],STARFALL[1]+height,STARFALL[2]+12.436),r*strength)
    else:
        smith=g.boss
        v=smith.duel
        amount=(smith.phase01 if smith.action=='windup' else 1.-_cease(smith.phase01/.38)
                if smith.action=='attack' else .0) if smith.alive else .0
        for i in range(2):
            s=float(i*2-1)
            travel=amount*.667+.067*math.sin(t*2.467+.87*i) if v.active else .0
            set_pose(147+i,(s*2.59,-30.91+travel,-36.522),_cy(t*.436)*.56)
            set_pose(149+i,(s*2.59,-29.1,-36.862),_cz(s*(travel*2.46+.173*t)))


def tribunal_bounds():
    # Terrain follows the original collision. Only solid additions at
    # player height need a barrier. The other side of the court stays open.
    for s in (-1.,1.):
        x=s*7.681
        yield x-1.749,x+1.749,192.958,196.11,69.6,85.7
        for j in range(2):
            x=s*(9.66+.76*j)
            z=190.083-3.519*j
            h=court_floor(x,z)
            r=.637 if j==0 else .54
            yield x-r,x+r,z-r,z+r,h-.7,h+2.
        # Fallen spines and sky-chain on the far side of the star tomb.
        x=STARFALL[0]+s*13.36
        yield x-2.475,x+2.475,STARFALL[2]+10.6,STARFALL[2]+15.1,31.,45.
        x=STARFALL[0]+s*9.187
        yield x-.671,x+.671,STARFALL[2]+12.47,STARFALL[2]+13.88,32.,35.22
        x=STARFALL[0]+s*11.82
        yield x-.372,x+.372,STARFALL[2]+7.41,STARFALL[2]+8.146,33.87,36.162
