"""The Rain Coast. Authored in metres, east / elevation / north, no runtime dependencies."""
import math

# The open plain shares coordinates, lighting and physics with the mountain pass.
COAST_ORIGIN=(-576.,0.,-896.)
COAST_SIZE=1152
COAST_STEP=2
TIDE=15.
HILL_CUT=(-80.,80.,-24.,228.)
OVERLOOK=(0.,88.,-710.)
MILL=(-222.,62.,-664.)
STARFALL=(-391.,34.,-503.)
VESPERS=(-319.,21.,-282.)
TUMULUS=(-249.,65.,-76.)
ARMILLARY=(12.,51.,-363.)
LIGHTHOUSE=(321.,103.,-284.)
QUARRY=(365.,59.,-523.)
BEARINGS=(218.,84.,-41.)
SALT_TOMB=(182.,32.,-721.)
FORD=(-132.,26.,-347.)
RELAY=(25.,67.,-111.)
SUMMIT=(0.,73.,-12.)
LONG_FORK=(-19.,62.,-568.)
SHELF=(166.,67.,-426.)
GAP_W=(-110.,63.,32.)
GAP_E=(121.,72.,38.)
PILGRIM_GATE=(0.,73.,-4.)

# Centre, half extents, transition. The outermost two align with the hand-cut
# footpaths either side of the switchbacks. There is no path round the north gate.
HEARTH_PADS=(
    ('rim',OVERLOOK,9.,9.,28.),('mill',MILL,16.,15.,28.),
    ('eclipse',STARFALL,20.,20.,26.),('priory',VESPERS,19.,25.,14.),
    ('cairn',TUMULUS,17.,15.,31.),('orbits',ARMILLARY,19.,19.,35.),
    ('kiln',LIGHTHOUSE,18.,18.,31.),('cut',QUARRY,19.,17.,26.),
    ('march',BEARINGS,16.,16.,28.),('sail',SALT_TOMB,14.,14.,17.),
    ('ford',FORD,10.,9.,22.),('relay',RELAY,13.,12.,23.),
    ('lintel',SUMMIT,9.,14.,30.),('west',(-60.,57.,101.),10.,7.,12.),
    ('east',(56.,67.,105.),11.,7.,13.))

# Each consecutive pair is genuinely walkable. A rider can also cross country.
COAST_ROADS=(
 ('pilgrim',4.,(OVERLOOK,(4.,88.,-700.),(19.,82.,-669.),(16.,73.,-625.),LONG_FORK,
       (-17.,58.,-505.),(11.,54.,-457.),(26.,51.,-412.),(16.,51.,-385.),ARMILLARY,
       (5.,51.,-342.),(-21.,55.,-311.),(-16.,59.,-269.),(4.,60.,-237.),(35.,62.,-211.),
       (43.,65.,-164.),(30.,67.,-125.),RELAY,(19.,67.,-99.),(-1.,70.,-67.),(0.,73.,-29.),SUMMIT)),
 ('winter',3.4,(OVERLOOK,(-11.,88.,-708.),(-60.,81.,-716.),(-116.,76.,-712.),(-169.,69.,-677.),
       (-200.,62.,-662.),MILL,(-244.,62.,-664.),(-302.,53.,-645.),(-349.,44.,-604.),
       (-360.,39.,-558.),(-386.,34.,-528.),STARFALL,(-390.,34.,-478.),(-382.,30.,-442.),
       (-351.,24.,-393.),(-350.,19.,-346.),(-319.,21.,-311.),VESPERS)),
 ('tide',3.1,(VESPERS,(-318.,21.,-251.),(-310.,20.,-222.),(-280.,29.,-196.),(-278.,44.,-153.),
       (-261.,56.,-117.),(-252.,65.,-94.),TUMULUS,(-223.,65.,-65.),(-181.,70.,-52.),(-156.,67.,-12.),GAP_W,
       (-92.,58.,71.),(-79.,57.,95.),(-68.,57.,97.34),(-54.,57.,97.34))),
 ('ferry',3.2,(VESPERS,(-296.,21.,-283.),(-261.,20.,-302.),(-214.,18.,-306.),(-168.,22.,-333.),
       (-145.,26.,-347.),FORD,(-119.,26.,-345.),(-76.,35.,-347.),(-39.,47.,-373.),(-12.,51.,-367.),ARMILLARY)),
 ('sail',2.9,(OVERLOOK,(11.,88.,-711.),(45.,79.,-731.),(80.,67.,-747.),(120.,52.,-743.),
       (144.,40.,-725.),(165.,32.,-721.),SALT_TOMB,(201.,32.,-715.),(235.,35.,-689.),
       (249.,37.,-650.),(300.,46.,-605.),(326.,56.,-562.),(353.,59.,-544.),QUARRY)),
 ('cinder',3.6,(QUARRY,(371.,59.,-502.),(392.,68.,-460.),(384.,76.,-416.),(342.,82.,-391.),
       (316.,93.,-345.),(321.,103.,-306.),LIGHTHOUSE,(324.,103.,-261.),(333.,108.,-229.),
       (324.,110.,-187.),(278.,98.,-153.),(238.,89.,-137.),(212.,85.,-98.),(215.,84.,-62.),BEARINGS,
       (196.,84.,-37.),(163.,82.,-18.),(133.,76.,7.),GAP_E,(100.,68.,75.),(78.,67.,101.),(50.,67.,101.43))),
 ('artisan',3.8,(ARMILLARY,(33.,51.,-364.),(86.,57.,-374.),(121.,60.,-408.),SHELF,
       (208.,81.,-396.),(229.,86.,-355.),(261.,94.,-315.),(299.,103.,-284.),LIGHTHOUSE)),
 ('vine',2.4,(LONG_FORK,(-67.,62.,-566.),(-123.,63.,-584.),(-165.,65.,-629.),(-198.,62.,-655.),MILL)),
 ('fan',2.4,(LONG_FORK,(27.,63.,-573.),(85.,65.,-552.),(125.,62.,-511.),(136.,65.,-466.),SHELF,
       (225.,62.,-455.),(282.,61.,-487.),(321.,59.,-505.),(344.,59.,-520.),QUARRY)),
 ('mourn',2.8,(MILL,(-225.,62.,-645.),(-233.,57.,-594.),(-220.,47.,-549.),
       (-170.,35.,-510.),(-143.,29.,-458.),(-153.,26.,-398.),(-140.,26.,-360.),FORD)),
 ('vow',2.7,(TUMULUS,(-225.,65.,-80.),(-174.,71.,-101.),(-114.,72.,-102.),(-65.,68.,-129.),
       (-20.,67.,-132.),(8.,67.,-115.),RELAY,(40.,67.,-113.),(85.,76.,-96.),(118.,77.,-61.),
       (155.,81.,-58.),(197.,84.,-54.),BEARINGS)),
 ('crown_west',2.5,(GAP_W,(-78.,66.,33.),(-47.,71.,11.),(-27.,73.,-9.),SUMMIT)),
 ('crown_east',2.5,(GAP_E,(86.,75.,32.),(54.,72.,11.),(33.,73.,-17.),SUMMIT)))

def field_road_lengths():
    return {name:sum(math.dist(a,b) for a,b in zip(line,line[1:])) for name,_,line in COAST_ROADS}

# Fixed sites also act as the map's north-up cartographic anchors. Channel 26
# starts the sea coast, keeping all existing numbers for the two lower levels.
SALT_LENS=(-4.26,85.6,-592.)
COAST_NODES=(OVERLOOK,MILL,STARFALL,VESPERS,TUMULUS,ARMILLARY,LIGHTHOUSE,QUARRY,
             BEARINGS,SALT_TOMB,FORD,RELAY,SALT_LENS)
COAST_NAMES=('风起台','赤帆磨坊','陨星海岬','潮声修院','千碑坡','失时天仪','长明冶塔',
             '赭石矿场','折戟关','白帆墓','苇渡','旧驿站','潮镜关')
HEARTHS=((-3.51,88.,-706.),(-215.,62.,-658.),(-324.,21.,-301.),
         (4.,51.,-372.),(310.,103.,-294.),(371.,59.,-534.),(20.,67.,-117.),
         (-240.,65.,-80.),(225.,84.,-53.))
HEARTH_NAMES=('风起台','赤帆磨坊','潮声修院','失时天仪','长明冶塔','赭石矿场','旧驿站','千碑坡','折戟关',
              '峡口','左右岸','中庭','王门')
ORACLES=((-330.,21.,-289.),(-308.,21.,-275.))
LIFT_TOP=39.
WATCH_FIRE=(321.,142.,-279.6)
# Concentric gimbals. Outer limits of the decorative teeth stay inside the
# open web of the next ring at every possible hinge angle.
ORBIT_RADII=(10.164,7.19,5.036)
# The two low piers flank the bearings, keeping the apertures at +/-75 degrees
# clear of stonework. Preserve the west approach and the southern entrance.
SIGHT_PIERS=tuple(math.radians(a) for a in (15,45,62,105,135,165,195,225,255,298,315,345))
WIND_BRAKE=(-225.,62.,-661.)
WINDMILL=(-229.,62.,-656.)
RELIC_SITES=((-242.,65.,-68.),(176.,32.,-718.),(356.,59.,-517.),(223.,84.,-33.),
             (-136.,26.,-339.),(33.,67.,-107.),(-391.,34.,-494.))
WILD_NAMES=('食星者','盐滩斥候','灰衣铳戟','盲钟僧','守矿人','赭岩槌手','关隘守誓人','断戟侍卫',
            '旧驿拦路人','食风犬卫','渡口留魂','窃火者','巡盐者','西坡守墓人','无名游骑')
WILD_FOES=(
    (-391.,-499.,14.,13.,3.18,1.31,225,29,'slam'),
    (-394.,-520.,6.,6.,2.36,.84,76,16,'thrust'),
    (-319.,-272.,6.8,6.3,2.16,.97,82,16,'sweep'),
    (-223.,-655.,5.1,5.1,2.19,1.13,75,17,'double'),
    (372.,-519.,8.,7.,2.41,.94,96,21,'thrust'),
    (357.,-516.,7.,6.,2.36,1.24,133,24,'slam'),
    (217.,-39.,7.2,9.,2.63,1.17,123,23,'sweep'),
    (225.,-34.,6.,5.,2.17,.84,84,17,'thrust'),
    (29.,-109.,6.,5.,2.17,.98,76,17,'double'),
    (-243.,-71.,7.,7.,2.51,1.01,104,22,'sweep'),
    (-134.,-345.,5.,5.,2.33,.91,80,18,'double'),
    (330.,-286.,5.,7.,2.31,1.,109,22,'thrust'),
    (178.,-719.,6.,8.,2.6,1.2,112,21,'sweep'),
    (-227.,-172.,10.,9.,2.21,.99,84,20,'double'),
    (126.,-510.,8.,9.,2.31,.98,90,21,'thrust'))

def coast_area(x,z):
    # Distance to the playable neck, not merely an arbitrary latitude line.
    return z< -7. or abs(x)>70. or (z<71. and abs(x)>48.)

def trail_camp(i):
    # Approach a basin from the south, clear of its physical stone lip.
    x,_,z=(HEARTHS+HIGHLAND_CAMPS)[i]
    return x,heath_height(x,z-1.56),z-1.56

# The salt customs is an optional crossing above the four-way junction.
# Each tuple is two station centres and a HALF width. The break is deliberate.
# Shared with Grape's stone flight generator, the camera probe and the game.
CAUSEWAY=(
    ((-23.,61.64,-553.),(-47.72,74.4,-553.),2.28),
    ((-50.,74.4,-550.72),(-50.,74.4,-556.),2.28),
    ((-50.,74.4,-556.),(-50.,85.6,-589.),2.28),
    ((-50.,85.6,-589.),(-50.,85.6,-592.),2.28),
    ((-52.28,85.6,-592.),(-28.1,85.6,-592.),2.28),
    ((-25.92,85.6,-592.),(32.28,85.6,-592.),2.28),
    ((30.,85.6,-592.),(30.,85.6,-589.),2.28),
    ((30.,85.6,-589.),(30.,75.4,-550.),2.28),
    ((30.,75.4,-550.),(30.,75.4,-547.),2.28),
    ((32.28,75.4,-547.),(27.8,75.4,-547.),2.28),
    ((27.8,75.4,-547.),(2.,61.35,-547.),2.28))
SALT_START=(-23.,61.64,-553.)
SALT_DOOR=(30.,85.6,-587.81)

def parapet_height(x,z,limit):
    h=-99.
    for a,b,w in CAUSEWAY:
        u,v=b[0]-a[0],b[2]-a[2]
        t=((x-a[0])*u+(z-a[2])*v)/(u*u+v*v)
        if not -.0001<=t<=1.0001:continue
        if max(abs(x-a[0]-t*u),abs(z-a[2]-t*v))>w+.016:continue
        y=a[1]+(b[1]-a[1])*t
        if y<=limit:h=max(h,y)
    return h

def salt_enclosure(x,z):
    return -66.<x<46. and -607.<z< -533.
