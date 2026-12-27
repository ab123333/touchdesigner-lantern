"""Lens controls for a paused, fully articulated Rain Coast frame."""
import copy
import math
import numpy as np


class CoastPortrait:
    HERO, OTHER, SCENE = 1, 2, 3

    def __init__(self, g):
        # Never let camera retraction or a look-around affect the combat
        # heading, attack phase, gait history, lock, torch or horse on resume.
        frozen = copy.copy(g)
        frozen.foes = [copy.copy(f) for f in g.foes]
        frozen.guide = copy.copy(g.guide)
        candidates = []
        self.packet = court_palette(frozen, candidates)
        self.subjects = {self.HERO: (g, 0)}
        self.cast = [(g, 0)] + candidates
        # The guide has a solid pedestal in both zones. Exclude just this
        # pedestal from sight rays to its owner. Gameplay collision stays live.
        def guide_base(box):
            a,b,c,d = box[:4]
            return (b-a <= .62 and d-c <= .62 and
                    abs(a+b-2*g.guide.x) < .001 and abs(c+d-2*g.guide.z) < .001)
        self.guide_base = guide_base
        frozen._walls = [box for box in g._walls if not guide_base(box)]
        locked = frozen.foes[g.locked] if 0 <= g.locked < len(frozen.foes) else None
        def distance(pair):
            f = pair[0]
            return math.hypot(f.x-g.x, f.z-g.z)
        candidates.sort(key=lambda pair: (pair[0] is not locked, distance(pair)))
        for f, slot in candidates:
            observer = frozen if slot == 8 else g
            if distance((f, slot)) <= 9.5 and observer._visible(f):
                self.subjects[self.OTHER] = f, slot
                break
        self.subjects[self.SCENE] = g, None
        self.kind = self.SCENE if g.first else self.HERO
        self.tips = True
        self.pad = False
        self.reset(g)

    def reset(self, g):
        f, slot = self.subjects[self.kind]
        self.zoom = 0.
        self.lift = .0
        self.free = self.kind == self.SCENE
        self.yaw = g.yaw if self.free else f.heading + math.pi + .213
        self.pitch = g.pitch if self.free else .045
        self.ground = np.array((f.x, f.y, f.z))
        self.altitude = f.y
        self.subject = f
        self.slot = slot
        self.ignore = self.guide_base if slot == 8 else None
        if self.free:
            self.eye = self.ground + np.array((0., 1.847 + .721*g.ride_mix, 0.))
            return
        row = 560 if slot == 10 else 152 + slot*24
        suit = self.packet[row:row+17]
        # Fit against the individual suit and its current animation, including
        # a rolling helm, a kneeling knight or a raised rider on a saddle.
        if g.contacts is not None:
            active = np.linalg.norm(suit[:,1,:3], axis=1) > .001
            vertical = np.einsum('ijk,ik->ij', g.contacts[slot], suit[:, 1, :3])
            high = vertical.max(1) + suit[:, 1, 3]
            low = vertical.min(1) + suit[:, 1, 3]
            # Leave space for the head of a raised weapon, especially
            # the two open prongs of the regent's bell staff. Ignore
            # stowed weapons, whose entire transform is zero.
            top = min(high[active].max(), high[:15].max()+.57*court_scale(slot))
            base = max(low[active].min(), low[:15].min()-.19*court_scale(slot))
        else:
            base, top = f.y, f.y + 2.1*court_scale(slot)
        if self.kind == self.HERO and g.ride_mix > .01:
            base = min(base, g.y)
        self.scale = court_scale(slot)
        self.span = max(1.57*self.scale, top-base)
        # Broader masks and high crowns should keep their lower face in
        # view. The central close-up still reads as a face, not a full suit.
        self.near = self.scale * (1.84 if slot in (1,10) else
                                  1.52 if slot in (3,4,5,6,8,9) else 1.23)
        self.middle = self.ground.copy()
        self.middle[1] = (top+base)*.5 + .023*self.scale
        self.mask = suit[2, :, 3] + suit[2, :, :3] @ np.array((.0, .135, .041))
        # A front view may start inside a pillar or behind the other fighter.
        # Select a clear nearby angle once. Subsequent turns follow the user.
        best = (-math.inf, self.yaw)
        for offset in (0., -.52, .52, -1.047, 1.047, -1.57, 1.57, -2.1, 2.1, math.pi):
            a = self.yaw + offset
            aim, arm, dist, want = self.orbit(g, a)
            score = min(1., dist / want) - .045*abs(offset)
            if self.obscured(aim, arm, dist):score -= .61
            if dist < self.minimum(want):score -= 1.
            if score > best[0]:best = score, a
            if score >= .999:break
        self.yaw = best[1]
        self.resolve(g, None)

    def obscured(self, aim, arm, dist):
        for other, slot in self.cast:
            if slot == self.slot:continue
            scale = court_scale(slot)
            for h in (.64, 1.37, 1.91):
                delta = np.array((other.x, other.y + h*scale, other.z)) - aim
                t = float(delta @ arm)
                reach = (.52 if slot not in (1,9,10) else .78)*scale
                if -.04 < t < dist + reach and np.linalg.norm(delta-t*arm) < reach:
                    return True
        return False

    def minimum(self, want):
        # Keep the near plane outside the helm and leave room for the hands.
        return max(.72*self.scale, .445*want)

    def resolve(self, g, old):
        # Preserve direct control along an obstruction. If only the last
        # few degrees would cross a wall, move up to that edge and allow an
        # immediate reversal. The previous frame is already collision-free.
        aim, arm, dist, want = self.orbit(g, self.yaw)
        if dist >= self.minimum(want):return
        if old is not None:
            new = self.yaw, self.pitch, self.zoom, self.lift
            lo, hi = .0, 1.
            for _ in range(5):
                u = (lo+hi)*.5
                self.yaw, self.pitch, self.zoom, self.lift = [
                    a+(b-a)*u for a,b in zip(old,new)]
                _, _, dist, want = self.orbit(g, self.yaw)
                if dist >= self.minimum(want):lo = u
                else:hi = u
            self.yaw, self.pitch, self.zoom, self.lift = [
                a+(b-a)*lo for a,b in zip(old,new)]
            return
        # In tight stairwells look down slightly, then try a higher focus.
        best = dist / want, self.yaw, self.pitch, self.zoom
        centre = self.yaw
        for self.pitch, self.zoom in ((.38,.0), (.62,.44), (.18,.87)):
            for delta in (0.,-.52,.52,-1.05,1.05,-1.57,1.57,-2.1,2.1,math.pi):
                self.yaw = centre+delta
                _, _, dist, want = self.orbit(g, self.yaw)
                if dist >= self.minimum(want):return
                if dist / want > best[0]:best = dist/want, self.yaw, self.pitch, self.zoom
        _, self.yaw, self.pitch, self.zoom = best

    def orbit(self, g, yaw):
        p = _cease(self.zoom)
        aim = self.middle*(1.-p) + self.mask*p
        aim[1] += self.lift*self.span
        aim[1] = max(self.altitude+.28, aim[1])
        cp = math.cos(self.pitch)
        arm = np.array((-math.sin(yaw)*cp, math.sin(self.pitch), -math.cos(yaw)*cp))
        want = self.span*1.73*(1.-p) + self.near*p
        want *= 1. + max(0., -self.zoom)*.87
        dist = _clip_boom(g, aim, arm, want, self.subject, self.ignore)
        if g.outside:
            for j in range(1, 23):
                t = dist*j/22.
                x,y,z = aim + arm*t
                if y < g.floor(x,z,max(self.altitude+.55,y+.55))+.16:
                    dist = max(.09,t-dist/22.)
                    break
        return aim, arm, dist, want

    def step(self, g, dt, b, edges):
        if 'journal' in edges:
            keys = list(self.subjects)
            self.kind = keys[(keys.index(self.kind)+1) % len(keys)]
            self.reset(g)
        if 'reset' in edges or 'heal' in edges:self.reset(g)
        if 'use' in edges:self.tips = not self.tips
        old = self.yaw, self.pitch, self.zoom, self.lift
        dt = max(0., min(.08, dt))
        self.zoom = max(-.52, min(1., self.zoom-dt*.88*b.get('dy',0.)))
        rate = 1.-(.68 if self.free else .37)*max(0., self.zoom)
        turn = b.get('turn',0.) or b.get('dx',0.)
        self.yaw += rate*(2.13*dt*turn + g.MOUSE_RADIANS*b.get('look_x',0.))
        self.pitch += rate*(1.48*dt*b.get('pitch',0.) + g.MOUSE_RADIANS*b.get('look_y',0.))
        self.pitch = max(-1.27 if self.free else -.51, min(1.32, self.pitch))
        if not self.free:
            climb = int(bool(b.get('accept'))) - int(bool(b.get('dodge') or b.get('run_key')))
            self.lift = max(-.89, min(.59, self.lift + dt*.5*climb))
            if old != (self.yaw, self.pitch, self.zoom, self.lift):self.resolve(g, old)

    def compose(self, g):
        d = self.packet.copy()
        d[537, 2] = self.kind, float(self.tips), self.zoom, float(self.OTHER in self.subjects)
        d[555, 0] = *self.ground, self.pad
        if self.kind != self.HERO:
            # Keep the actual torch light, but take the rider, horse and
            # raised sword out of the other subject's foreground. The rig
            # stays intact in the frozen packet and is back on the next cut.
            d[152:176] = 0.
            d[615] = 0.
            if g.ride_mix > .0:d[392:425] = 0.
        if self.free:
            d[28, 0] = *self.eye, .0
            d[143, 0, 1] = 84. - max(0., self.zoom)*62. + max(0., -self.zoom)*31.
        else:
            aim, arm, dist, want = self.orbit(g, self.yaw)
            d[28, 0] = *(aim+dist*arm), dist
            fov = 67. - 29.*_cease(self.zoom)
            d[143, 0, 1] = min(106., math.degrees(2.*math.atan(
                math.tan(math.radians(fov*.5))*want/max(dist,.12))))
        d[28, 1, 0:2] = self.yaw, self.pitch
        return d
