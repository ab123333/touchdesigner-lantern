"""Pose driver for the four touch-reactive bookbinder renderers, called by book_lifecycle."""
import math


def ease01(v):
    v = max(0., min(1., v))
    return v*v*(3.-2.*v)


class BinderyMotion:
    def __init__(self):
        self.reset()

    def reset(self):
        self.last = None
        self.cycle = self.walk = self.air = self.speed_y = self.lean = 0.
        self.turn = self.tail = 1.
        self.crouch = self.push = self.reach = self.look = 0.
        self.hand = (36., -61.)
        self.land = self.gesture = self.cast = self.brake = self.hit = 0.
        self.wake = 0.
        self.dash = self.scare = self.drag = 0.
        self.event = None
        self.clock = 0.

    def sample(self, scene, game, dt):
        dt = min(.08, max(0., dt))
        def follow(old, target, rate):
            return target + (old-target)*math.exp(-rate*dt)

        island, lesson, attic = scene==3, scene==0, scene==1
        clock = game.time if lesson else game.clock
        if self.last is None or clock < self.clock:
            self.reset()
            self.last = (game.x, game.y, True, 0.)
            self.turn = self.tail = game.face
        self.clock = clock
        px, py, planted, cart = self.last
        ground = True if island else bool(game.support) if attic else game.grounded
        self.last = (game.x, game.y, ground, getattr(game, 'cart', 0.))
        dx, dy = game.x-px, game.y-py
        distance = math.hypot(dx,dy) if island else abs(dx)
        scale = (124., 1.59, 1.78, 2.)[scene]
        travel = min(distance*scale, 680.*dt)
        stride = (207., 144., 150., 163.)[scene]
        face = game.face
        action = -1.
        direction = 0
        dash_phase = -1.
        use = look = lift = crouch = push = happy = fear = 0.
        hand = (36., -61.)
        event = None
        self.gesture = max(0., self.gesture-dt)
        self.cast = max(0., self.cast-dt)
        self.hit = max(0., self.hit-dt)
        if lesson:
            if game.attack_time>0:
                action = 1.-game.attack_time/.24
                direction = game.attack_dir
            if game.dash_time>0:
                dash_phase = 1.-game.dash_time/.16
            if game.blade_phase and game.blade_age<.40:
                self.cast = .4-game.blade_age
            look = .25*direction + .21*(game.lesson==4)
            if game.lesson==6 and abs(game.x-6.75)<.75:
                hand,use=(46.,-80.),.84
        elif island:
            if game.dashing>0:
                dash_phase=1.-game.dashing/.17
            look = (.72 if game.focus in (0,1,2,5,6,7) else -.64 if game.focus in (4,8) else 0.)
            if game.mode:
                face=1.
                use=1.
                flick = math.sin(math.pi*ease01(game.action/.29))
                hand=(44.+14.*flick,-69.-37.*flick+4.*math.sin(clock*8.))
            elif game.focus==5 and game.gauge>0 and not game.stamps & 4:
                use=1.
                hand=(47.,-92.-22.*game.gauge)
            elif game.focus==3 and not game.stamps & 1:
                hand,use=(37.,-76.-14.*game.gauge),.78
            elif game.focus>=9:
                look=.7
                use=.78+.20*math.sin(clock*5.)
                hand=(44.,-95.+12.*math.cos(clock*5.))
            if game.burst>0:
                happy=math.sin(math.pi*min(1.,(1.45-game.burst)/.75))
                use=happy
                hand=(52.,-137.)
                lift=26.*happy
            fear=float(game.notice>0. and game.note in (9,10))
        elif attic:
            event=game.phase
            if game.phase in (5,6,7):
                # Matches SHADOW_HAND in the collision solver at a 0.63 pixel scale.
                use=1.
                hand=(71.,-152.+game.grab*89.)
                look=.88
            elif game.phase in (0,1):
                use=float(game.ready or game.phase==1)
                hand=(40.,-27.)
                crouch=use*.69
            elif game.phase in (2,3):
                use=float(game.ready or game.phase==3)
                hand=(51.,-98.+32.*min(1.,game.hold/.88))
                look=.7
            elif game.phase==4 and game.ready:
                hand,use=(45.,-35.),1.
                crouch=.5
        else:
            event=(game.phase,game.latch)
            push=float(cart>0 and game.cart>cart and game.phase==0)
            crouch=float(game.crouching)
            fear=max(game.notice*1.85,game.detection)
            if push:
                use=1.
                hand=(73.,-75.)
            elif game.phase in (1,2,3) and game.can_interact():
                use=.7
                hand=(48.,-107. if game.phase==1 else -60.)
                look=.55 if game.phase==1 else 0.
            if game.notice>.45:
                self.hit=.24
        planks = getattr(game,'planks',None)
        if planks and planks.active:
            # Turn toward the suspended board, then follow the hand across the gap.
            target = planks.held if planks.held>=0 else planks.hover
            if target<0:
                target = 1 if planks.mask==1 else 0
            actor_x = 640.+(game.x-3.03*math.tanh(.42*(game.x+.82)))*1280./10.6 if lesson else game.x
            delta=planks.pos[target][0]-actor_x
            face=math.copysign(1.,delta) if abs(delta)>29. else math.copysign(1.,self.turn)
            look=.52
            if planks.held>=0:
                target_y=planks.pos[planks.held][1]
                use=1.
                hand=(65.,-127.+.18*(target_y-235.))
                look=max(-.4,min(.88,(402.-target_y)/168.))
                crouch=.30*float(planks.aligned)
            else:
                use=.44
                hand=(48.,-77.)
        if self.event is not None and event!=self.event:
            self.gesture=.39
        self.event=event
        if self.gesture and not (attic and game.phase in (5,6,7)):
            tug=math.sin(math.pi*self.gesture/.39)
            use=max(use,tug)
            hand=(49.-17.*tug,-94.+43.*tug)
        if ground and not planted:
            self.land=.23
        else:
            self.land=max(0.,self.land-dt)
        weight = min(1.,travel/max(dt*235.,.001)) if ground else 0.
        if self.walk>.85 and weight<.05 and ground:
            self.brake=.25
        self.brake=max(0.,self.brake-dt)
        self.walk=follow(self.walk,weight,16.)
        if ground:
            self.cycle=(self.cycle+math.tau*travel/stride)%math.tau
        self.turn+=max(-dt*12.,min(dt*12.,face-self.turn))
        self.tail=follow(self.tail,self.turn,8.)
        self.air=follow(self.air,float(not ground),25.)
        vy=0. if island else game.vy/8. if lesson else -game.vy/400.
        self.speed_y=follow(self.speed_y,max(-1.,min(1.,vy)),20.)
        self.dash=follow(self.dash,float(dash_phase>=0),29. if dash_phase>=0 else 15.)
        if dash_phase>=0.:
            self.wake=.08
            dash_phase*=2./3.
        elif self.wake>0.:
            self.wake=max(0.,self.wake-dt)
            dash_phase=1.-self.wake/.24
        self.drag=follow(self.drag,self.walk+.85*self.dash,8.)
        self.push=follow(self.push,push,17.)
        self.crouch=follow(self.crouch,crouch,16.)
        self.look=follow(self.look,look,11.)
        self.reach=follow(self.reach,use,21.)
        self.hand=tuple(follow(a,b,21.) for a,b in zip(self.hand,hand))
        self.scare=follow(self.scare,min(1.,fear),12.)
        self.lean=follow(self.lean,.16*self.walk+.30*self.push+.28*self.dash-.20*self.brake/.25,18.)
        return ((clock,self.cycle,self.walk,self.turn),
                (self.air,self.speed_y,self.land/.23,self.lean),
                (self.look,self.crouch,self.push,self.scare),
                (*self.hand,self.reach,self.gesture/.39),
                (action,direction,dash_phase,self.cast/.4),
                (scene,happy,lift,self.hit/.24),
                (self.tail,self.dash,self.drag,self.brake/.25))
