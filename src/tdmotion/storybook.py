"""Fixed-step co-operative interactions for the three paper-theatre spreads."""
from dataclasses import dataclass
import math

from .knight_game import Game, Input, STEP, approach, segment_distance


@dataclass
class BookInput(Input):
    throw: bool = False
    interact: bool = False
    raised: float = 0.0
    spread: float = 0.0
    low: float = 0.0
    tracked: bool = False


LANTERNS = ((-3.1, 1.12), (2.6, 1.12))
TIDE_LANTERNS = (2.15, 3.65, 5.15)
BELLS = ((2.3, 1.0), (2.3, 2.45))
EXIT_X = 6.75
SPAWN_X = -6.8
FLOOR = ((-8.0, 8.0, -2.5, 0.0),)
BANKS = ((-8.0, -1.45, -2.5, 0.0), (1.45, 8.0, -2.5, 0.0))
BRIDGE = ((-1.45, -.53, -.25, 0.0), (.53, 1.45, -.25, 0.0))
TURN_SECONDS = 1.65
CAMERA_SETTLE_SECONDS = .78


class StorybookGame(Game):
    """The tracked performer operates the paper machinery, the knight acts on it."""

    def __init__(self):
        super().__init__()
        self.previous.update(throw=False, interact=False)
        self.cast_serial = 0
        self.boss_contact_enabled = self.boss_limb_enabled = False
        self.enemy_hp[:] = [0, 0]
        self.finished = False
        self.turn_elapsed = None
        self._open_page(0)
        self.camera_settle = 1.0

    def _open_page(self, page):
        self.page = page
        self.camera_settle = 0.0
        self.mask = 0
        self.door_age = 0.0
        self.last_lamp = -1
        self.turn_elapsed = None
        self.pose_charge = self.bridge = self.bridge_hold = 0.0
        self.pose_active = self.crossed_midstream = False
        self.objective_flash = self.mistake_flash = 0.0
        self.platforms = BANKS if page == 1 else FLOOR
        self.last_strike = -1
        self._place_knight(SPAWN_X)

    def _place_knight(self, x):
        self.x, self.y, self.face = x, 0.0, 1.0
        self.vx = self.vy = self.knockback_x = 0.0
        self.jump_buffer = self.hurt_time = self.hitstop = 0.0
        self.attack_time = self.dash_time = 0.0
        self.attack_cooldown = self.dash_cooldown = 0.0
        self.grounded = self.air_dash = True
        self.wall, self.air_jumps = 0, 1
        self.coyote = .1
        self.camera_x = 0.0
        self.blade_x, self.blade_y = x, .72
        self.blade_base_y = .72
        self.blade_cd = self.blade_age = 0.0
        self.blade_face = 1.0
        self.blade_phase = 0
        self.blade_trail = []
        self.blade_note = None

    @property
    def goal_ready(self):
        return self.mask == (15 if self.page == 1 else 3)

    def _pose_step(self, controls):
        if not controls.tracked:
            self.pose_charge = 0.0
            self.pose_active = False
            return
        signal = (controls.raised if self.page == 0 else controls.spread
                  if self.page == 1 else controls.raised if self.mask & 1 else controls.low)
        confidence = max(0.0, min(1.0, signal)) if math.isfinite(signal) else 0.0
        speed = 4.8 if confidence >= self.pose_charge else 2.5
        self.pose_charge = approach(self.pose_charge, confidence, STEP * speed)
        threshold = .43 if self.pose_active else .70
        self.pose_active = confidence >= .43 and self.pose_charge >= threshold

    def _mark(self, bit):
        self.mask |= bit
        self.hits += 1
        self.objective_flash = 1.0

    def _strike_lanterns(self):
        if not self.pose_active or not (.0672 < self.attack_time < .145):
            return
        if self.last_strike == self.attack_serial:
            return
        for i, (x, y) in enumerate(LANTERNS):
            dx, dy = x - self.x, y - (self.y + .66)
            if self.attack_dir:
                hit = abs(dx) <= .68 and 0 <= dy * self.attack_dir <= 1.40
            else:
                hit = -.10 <= dx * self.face <= 1.40 and abs(dy) <= .85
            if hit and not self.mask & (1 << i):
                self.last_strike = self.attack_serial
                self._mark(1 << i)
                return

    def nearby_lamp(self):
        if self.page != 1 or not self.mask & 1 or not self.grounded:
            return -1
        for i, x in enumerate(TIDE_LANTERNS):
            if not self.mask & (2 << i) and abs(self.x - x) <= .54:
                return i
        return -1

    def _fold_bridge(self):
        # A short mechanical latch lets a single performer release the gesture
        # and take the controller. A completed crossing pins the bridge open.
        if self.pose_active:
            self.bridge_hold = 2.4
        else:
            self.bridge_hold = max(0.0, self.bridge_hold - STEP)
        deployed = bool(self.mask & 1) or self.bridge_hold > 0
        self.bridge = approach(self.bridge, float(deployed), STEP * (2.3 if deployed else 1.35))
        if self.mask & 1:
            self.platforms = FLOOR
        else:
            self.platforms = BANKS + BRIDGE if self.bridge >= .84 else BANKS

    def _cross_current(self, old_x, was_dashing):
        if self.mask & 1:
            # Both leaves lock together after the knight reaches the far bank.
            self.platforms = FLOOR
            return
        if old_x < 0 <= self.x:
            dashed = was_dashing or self.dash_time > 0
            self.crossed_midstream = bool(dashed and self.bridge >= .84 and self.y > -.28)
            if not self.crossed_midstream:
                self._miss_crossing()
                return
        if self.y < -.70:
            self._miss_crossing()
        elif self.x < -1.45:
            self.crossed_midstream = False
        elif self.crossed_midstream and self.x >= 1.45 and self.grounded:
            self._mark(1)
            self.platforms = FLOOR

    def _miss_crossing(self):
        self._place_knight(-2.10)
        self.crossed_midstream = False
        self.mistake_flash = 1.0

    def _blade_step(self, pressed):
        self.blade_cd = max(0.0, self.blade_cd - STEP)
        if pressed and not self.blade_phase and not self.blade_cd:
            self.cast_serial += 1
            self.blade_face = self.face
            self.blade_phase, self.blade_age, self.blade_cd = 1, 0.0, 2.0
            self.blade_x, self.blade_y = self.x, self.y + .72
            self.blade_base_y = self.blade_y
            self.blade_trail.clear()
            self.blade_note = None
            if self.page == 2 and self.pose_active and not self.goal_ready:
                # The gesture selects a string as the blade leaves the hand.
                self.blade_note = 1 if self.mask & 1 else 0
        if not self.blade_phase:
            return
        old = (self.blade_x, self.blade_y)
        self.blade_age += STEP
        if self.blade_phase == 1:
            self.blade_x += self.blade_face * 9 * STEP
            progress = min(1.0, self.blade_age / .52)
            if self.blade_note is None:
                self.blade_y = self.blade_base_y + .46 * math.sin(math.pi * progress)
            else:
                rise = min(1.0, self.blade_age / .22)
                ease = rise * rise * (3 - 2 * rise)
                self.blade_y = self.blade_base_y + (BELLS[self.blade_note][1] - self.blade_base_y) * ease
        else:
            dx, dy = self.x - self.blade_x, self.y + .72 - self.blade_y
            distance = math.hypot(dx, dy)
            travel = 14 * STEP
            if distance <= travel:
                self.blade_phase = 0
                return
            self.blade_x += travel * dx / distance
            self.blade_y += travel * dy / distance
        current = (self.blade_x, self.blade_y)
        if self.blade_note is not None:
            bell = BELLS[self.blade_note]
            distance, _, _ = segment_distance(old, current, bell, bell)
            if distance <= .34 and not self.mask & (1 << self.blade_note):
                self._mark(1 << self.blade_note)
                self.pose_charge, self.pose_active = 0.0, False
        self.blade_trail.append((self.blade_x, self.blade_y, self.blade_phase))
        self.blade_trail = self.blade_trail[-17:]
        if self.blade_phase == 1 and self.blade_age >= .52:
            self.blade_phase = 2

    def _step(self, controls, edges):
        if self.finished:
            self.time += STEP
            if edges.intersection(("reset", "jump")):
                self.finished = False
                self._open_page(0)
            return
        if self.turn_elapsed is not None:
            self.time += STEP
            self.turn_elapsed += STEP
            if self.turn_elapsed + 1e-9 >= TURN_SECONDS:
                if self.page == 2:
                    self.finished, self.turn_elapsed = True, None
                    self.camera_settle = 0.0
                else:
                    self._open_page(self.page + 1)
            return
        if "reset" in edges:
            self._open_page(self.page)
            self.camera_settle = 1.0
            return
        self.door_age = self.door_age + STEP if self.goal_ready else 0.0
        self.camera_settle = min(1.0, self.camera_settle + STEP / CAMERA_SETTLE_SECONDS)
        self._pose_step(controls)
        self.objective_flash = max(0.0, self.objective_flash - STEP * 1.6)
        self.mistake_flash = max(0.0, self.mistake_flash - STEP * 1.8)
        if self.page == 1:
            self._fold_bridge()
        old_x, was_dashing = self.x, self.dash_time > 0
        super()._step(controls, edges)
        self.x = max(-7.75, min(7.75, self.x))
        self.camera_x = 0.0
        if self.page == 0:
            self._strike_lanterns()
        elif self.page == 1:
            self._cross_current(old_x, was_dashing)
            if "interact" in edges:
                lamp = self.nearby_lamp()
                if lamp >= 0:
                    self.last_lamp = lamp
                    self._mark(2 << lamp)
        self._blade_step("throw" in edges)
        if self.goal_ready and self.x >= EXIT_X and self.y < 1.5:
            self.turn_elapsed = 0.0

    def channels(self):
        result = super().channels()
        if self.goal_ready:
            target = (EXIT_X, .8)
        elif self.page == 0:
            target = LANTERNS[1 if self.mask & 1 else 0]
        elif self.page == 1:
            target = (next(x for i, x in enumerate(TIDE_LANTERNS) if not self.mask & (2 << i)), 1.12) if self.mask & 1 else (0.0, 0.0)
        else:
            target = BELLS[1 if self.mask & 1 else 0]
        turning = self.turn_elapsed is not None
        result.update(
            page=self.page, next_page=min(2, self.page + int(turning)),
            turning=float(turning), turn=self.turn_elapsed / TURN_SECONDS if turning else 0.0,
            finished=float(self.finished), mask=self.mask, goal_ready=float(self.goal_ready),
            camera_settle=self.camera_settle, door_age=self.door_age,
            last_lamp=self.last_lamp, lamp_near=self.nearby_lamp(),
            pose_charge=self.pose_charge, pose_active=float(self.pose_active), bridge=self.bridge,
            objective_flash=self.objective_flash, mistake_flash=self.mistake_flash,
            target_x=target[0], target_y=target[1], bell_high=float(bool(self.mask & 1)),
            book_time=self.time, blade_phase=self.blade_phase, blade_cd=self.blade_cd,
            blade_x=self.blade_x, blade_y=self.blade_y,
            blade_angle=self.blade_face * (-20 + self.blade_age * 550)
        )
        return result
