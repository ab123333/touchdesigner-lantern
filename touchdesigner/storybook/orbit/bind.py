"""Only install the cinematic in the integrated campaign, never the standalone component."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def connect_host(source, change):
    # Limit discovery to the portable bundle and an explicit CT5Sprint.path override.
    source = change(source, "    hints.append(Path('F:/RaceWestRelease/Sprint/Windows'))\n", "")
    source = change(source, 'if not focused:keys=0', "if not focused or getattr(self,'hold',False):keys=0")
    return change(source, '4 if self.frame else 0', "4 if self.frame and not getattr(self,'hold',False) else 0")


def connect_campaign(source, change):
    # Hook only the modal race, leaving the campaign clock and chapter saves untouched.
    source = change(source, '        self.suspended = []', '''        self.suspended = []
        self.passage = self.game.op('ct5_departure').module.Passage(self,project.folder)''')
    source = change(source, "                self.game.op('ct5_host').module.game_path()",
                    "                exe = self.game.op('ct5_host').module.game_path()")
    source = change(source, '''                self.route.par.index = 1
                return''', '''                self.route.par.index = 1
                try:
                    self.passage.begin(exe)
                except Exception:
                    import traceback
                    traceback.print_exc()
                    self.passage.end('unavailable')
                return''')
    source = change(source, '''        self.running = False
        self.router.stop()''', '''        self.running = False
        self.passage.exit()
        self.router.stop()''')
    return change(source, '''            if not self.router.pump(self.game, frame):
                self.leave()''', '''            if not self.router.pump(self.game, frame):
                self.leave()
            else:
                try:
                    self.passage.step()
                except Exception:
                    import traceback
                    self.passage.failure = traceback.format_exc()
                    traceback.print_exc()
                    self.passage.end('unavailable')''')


def connect_island(params, shader, change):
    params = change(params,'vec4name 67108864 uFestival','vec4name 67108864 uFestival\nvec5name 67108864 uFlying')
    shader = change(shader,'if(uView.z<.33)islandLegend(s);','if(uView.z<.33 && uFlying.x<.5)islandLegend(s);')
    return params, 'uniform vec4 uFlying;\n'+shader


def add_screen(node):
    node('ct5_departure','DAT:text',1740,885,parm='language 67108864 text',source=(HERE/'departure.py').read_text(encoding='utf-8'))
    node('ct5_film','TOP:moviefilein',1740,750,parm='playmode 67108864 specify\nindexunit 67108864 indices\nprereadframes 67108864 6')
    node('ct5_cross_pixel','DAT:text',1950,885,parm='language 67108864 text',source=(HERE/'crossing.glsl').read_text(encoding='utf-8'))
    node('ct5_crossing','TOP:glsl',1950,750,('chapter_turn','island_scene','ct5_film'),
         'pixeldat 67108864 ct5_cross_pixel\noutputresolution 67108864 custom\nresolutionw 67108864 1280\nresolutionh 67108864 720\nresmult 67108864 off\ntops 67108864 /project1/knight_game/ct5_video\nvec0name 67108864 uFlight')
