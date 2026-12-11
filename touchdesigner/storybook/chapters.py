"""Chapter routing for the campaign Execute DAT. All scenes share one PLAY panel."""
import time

CHAPTERS = (
    ('book_callbacks', 'game_state'),
    ('folk_callbacks', 'folk_state'),
    ('night_callbacks', 'night_state'),
)


class Campaign:
    def __init__(self, game):
        self.game = game
        self.models = [game.op(callback).module for callback, _ in CHAPTERS]
        self.states = [game.op(state) for _, state in CHAPTERS]
        self.display = game.op('chapter_turn')
        self.current = 0
        self.choice = 0
        self.menu = False
        self.progress = 1.
        self.held = set()
        self.blocked = False
        self.last = time.monotonic()
        for i, model in enumerate(self.models):
            model.running = i == 0
        game.op('current_page').par.index = 0
        game.op('previous_page').par.index = 0
        self.display.par.vec0valuex = 1.
        self.display.par.vec0valuez = 0.
        self.display.par.vec0valuew = 0.
        self.draw_menu()

    def draw_menu(self):
        self.display.par.vec1valuex = int(self.menu)
        self.display.par.vec1valuey = self.choice

    def buttons(self):
        group = self.game
        keyboard = group.op('keyboard')
        pad = group.op('dualsense_raw')

        def value(node, name):
            channel = node[name]
            return float(channel[0]) if channel is not None else 0.

        def key(name):
            return bool(group.par.Keyboard) and value(keyboard, 'k' + name) > .5

        connected = value(pad, 'connected') > .5
        axis = value(pad, 'lx') if connected else 0.
        return {
            'menu': key('m') or (connected and value(pad, 'b10') > .5),
            'accept': key('z') or (connected and value(pad, group.par.Jumpbutton.eval()) > .5),
            'left': key('a') or axis < -.55,
            'right': key('d') or axis > .55,
            'restart': key('r'),
            '1': key('1'), '2': key('2'), '3': key('3')
        }

    def open_chapter(self, target):
        self.menu = False
        self.choice = target
        self.draw_menu()
        old = self.current
        self.models[old].running = False
        self.game.op('previous_page').par.index = old
        self.current = target
        model = self.models[target]
        model.restart()
        model.running = False
        self.states[target].cook(force=True)
        self.game.op('current_page').par.index = target
        self.progress = 0.
        self.display.par.vec0valuex = 0.
        self.display.par.vec0valuey = -1 if target < old else 1
        self.display.par.vec0valuez = target
        self.display.par.vec0valuew = old
        self.blocked = True

    def resume(self):
        model = self.models[self.current]
        model._last_time = None
        model.running = True
        self.blocked = False

    def update(self, buttons, dt):
        down = {name for name, pressed in buttons.items() if pressed}
        edges = down - self.held
        self.held = down
        if self.progress < 1.:
            self.progress = min(1., self.progress + dt / 1.05)
            self.display.par.vec0valuex = self.progress
            if self.progress >= 1.:
                self.game.op('previous_page').par.index = self.current
            return
        if self.blocked:
            if 'accept' in down or 'menu' in down:
                return
            self.resume()
        if 'menu' in edges:
            self.menu = not self.menu
            self.choice = self.current
            self.models[self.current].running = False
            self.blocked = not self.menu
            self.draw_menu()
            return
        for i, shortcut in enumerate(('1', '2', '3')):
            if shortcut in edges:
                if self.current == i:
                    self.menu = False
                    self.draw_menu()
                    self.resume()
                else:
                    self.open_chapter(i)
                return
        if self.menu:
            self.choice = (self.choice + int('right' in edges) - int('left' in edges)) % 3
            self.draw_menu()
            if 'accept' in edges:
                if self.choice == self.current:
                    self.menu = False
                    self.blocked = True
                    self.draw_menu()
                else:
                    self.open_chapter(self.choice)
            return
        model = self.models[self.current]
        if 'accept' in edges:
            if self.current == 0 and model._game.finished and 'restart' not in down:
                self.open_chapter(1)
                return
            if self.current == 2 and model._game.fold >= 1.:
                self.open_chapter(0)
                return
        self.states[self.current].cook(force=True)
        if self.current == 0:
            _tutorial_frame(absTime.frame)
        elif self.current == 1 and model._game.phase == 9:
            self.open_chapter(2)

    def frame(self):
        now = time.monotonic()
        dt = max(0., min(.08, now - self.last))
        self.last = now
        if bool(self.game.par.Active):
            self.update(self.buttons(), dt)


_tutorial_start = onStart
_tutorial_frame = onFrameStart
_campaign = None


def onStart():
    global _campaign
    restore_assets(parent())
    _tutorial_start()
    _campaign = Campaign(parent())


def onFrameStart(frame):
    if _campaign is not None:
        _campaign.frame()
