"""Single continuous practice course. Embedded below StorybookGame in the Script CHOP."""
if 'StorybookGame' not in globals():
    from .storybook import StorybookGame, Game, STEP, FLOOR, BookInput
    from .planks import PlankPuzzle


class Primer(StorybookGame):
    def __init__(self):
        super().__init__()
        self.lesson = 0
        self.planks = PlankPuzzle()
        self.platforms = ((-8.,4.55,-2.5,0.), (6.10,8.,-2.5,0.), (-5.02,-4.37,0.,.55))
        self.dash_start = None

    @property
    def goal_ready(self):
        return self.lesson >= 6

    def learn(self):
        self._mark(1 << self.lesson)
        self.lesson += 1

    def _step(self,controls,edges):
        if 'reset' in edges:
            self.__init__()
            self.accumulator = STEP
            self.previous['reset'] = True
            return
        if self.finished:
            return
        if self.planks.active:
            controls, edges = BookInput(), set()
        if self.lesson==5 and self.planks.complete:
            self.platforms += ((4.55,6.10,-.2,0.),)
            self.learn()
        self.camera_settle = min(1.,self.camera_settle+STEP*1.32)
        self.door_age += STEP if self.goal_ready else 0.
        self.objective_flash = max(0.,self.objective_flash-STEP*1.65)
        old = self.x
        Game._step(self,controls,edges)
        self.camera_x = 0.
        self.x = min(7.33,max(-7.28,self.x))
        if self.lesson == 0 and self.x >= -6.12:
            self.learn()
        # A waist-high hurdle and a ribbon fence. No bypass by air-dashing.
        if self.lesson==1 and self.x > -4.28 and self.y>=.52:
            self.learn()
        if self.lesson==2:
            if (self.face>0 and self.attack_dir==0 and .067<=self.attack_time<=.155
                    and -3.97<=self.x<=-2.83 and self.y<.94):
                self.learn()
            else:
                self.x = min(-2.91,self.x)
        if self.lesson==3:
            if self.dash_time>0 and self.face>0 and old<=-.70:
                self.dash_start = old
            if self.dash_start is not None and self.x>=.54:
                self.learn()
            elif self.dash_time<=0 or self.face<0:
                self.dash_start = None
                self.x = min(-.80,self.x)
        self._blade_step('throw' in edges)
        if self.lesson==4:
            self.x = min(2.56,self.x)
            if self.blade_phase and abs(self.blade_x-4.15)<.36 and abs(self.blade_y-1.12)<.59:
                self.learn()
        if self.lesson==5:
            self.x=min(4.15,self.x)
            if self.x>=3.53 and self.grounded:
                self.dash_time=self.vx=self.jump_buffer=0.
                self.planks.start(self.x)
        if self.lesson==6 and abs(self.x-6.75)<.75 and 'interact' in edges:
            self.learn()
            self.finished = True
        if (self.x in (-2.91,-.80,2.56) or abs(self.x)>7.27):
            self.vx=0.

    def channels(self):
        out=super().channels()
        out.update(lesson=self.lesson,target_x=(-6.12,-4.7,-2.59,0.,4.15,5.325,6.75,6.75)[self.lesson])
        return out
