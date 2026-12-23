"""Add the Sump excursion to Lantern_Unified.toe, leaving the original intact.

    python tools/pack_sump.py dist/base/Lantern_Unified.toe <new-folder> [--bin F:/TouchDesigner/bin]
"""
import argparse
import base64
import filecmp
import hashlib
from pathlib import Path
import shutil
import struct
import subprocess


ROOT = Path(__file__).resolve().parents[1]
SUMP = ROOT / 'touchdesigner/storybook/sump'
NAME = 'Lantern_Sump.toe'
MUSIC = 'assets/sump/bgm.mp3'


def source(path):
    return path.read_text(encoding='utf-8-sig')


def change(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one Unified graph or DAT anchor: {old!r}')
    return text.replace(old, new)


def lifecycle(life):
    life = change(life, '_campaign = UnifiedCampaign(parent())',
                  '_campaign = SumpCampaign(parent())')
    life = change(life, '(595,731))', '(595,731), (1248,576))')
    life = change(life, '(509,733,70,26))', '(509,733,70,26),(1248,535,61,25))')
    # The well is a separate excursion, not a stall or a chapter index.
    life = change(life, '        if i==12:\n            if press:', """        if i==13:
            if press:
                self.dashing = self.speed = 0.
                return 'sump'
            return
        if i==12:
            if press:""")
    life = change(life, '        if i==12:\n            return 77', """        if i==13:
            return 49
        if i==12:
            return 77""")
    life = change(life, "for k in '1234'", "for k in '12345'")
    shortcut = "            if self.island.fair.mode == 0 and ('4' in edges or 'race_sticks' in edges):"
    life = change(life, shortcut, """            if self.island.fair.mode == 0 and '5' in edges:
                self.enter_sump()
                return
""" + shortcut)
    entry = "            if target=='ct5':"
    life = change(life, entry, """            if target=='sump':
                self.enter_sump()
                return
""" + entry)
    # The race takes over the regular campaign frame. Keep the music ticking
    # through its arrival film, the drive, and the handoff back to the island.
    life = change(life, '''    if _campaign is not None and not _campaign.race.consume_frame(frame):
        _campaign.frame()''', '''    if _campaign is not None:
        modal = _campaign.music_menu.poll(_campaign)
        if _campaign.race.running and _campaign.race.router.host is not None:
            _campaign.race.router.host.music_menu = modal
        if not _campaign.race.consume_frame(frame) and not modal:
            _campaign.frame()
        _campaign.update_music()''')
    return '\n'.join([life, source(SUMP / 'mouse.py'), source(SUMP / 'music.py'),
                      source(ROOT / 'src/tdmotion/sump_snap.py'), source(SUMP / 'stage.py')])


def assemble(folder, name):
    """Edit the expanded Unified archive, using its Text DAT header and TOC."""
    folder = Path(folder)
    prefix = 'project1/knight_game/'
    g = folder / (name + '.dir') / prefix
    toc = folder / (name + '.toc')
    items = source(toc).splitlines()
    header = (g / 'book_callbacks.text').read_bytes()[:23]
    dat_parm = (g / 'book_callbacks.parm').read_bytes()

    def read(key):
        return (g / (key + '.text')).read_bytes()[27:].decode('utf-8')

    def write(key, value):
        (g / key).write_bytes(value.encode('utf-8') if isinstance(value, str) else value)
        if prefix + key not in items:
            items.insert(items.index('.application'), prefix + key)

    def node(key, kind, x, y, inputs=()):
        wires = ''
        if inputs:
            wires = 'inputs\n{\n' + ''.join(f'{i} \t{op}\n' for i, op in enumerate(inputs)) + '}\n'
        write(key + '.n', f'{kind}\ntile {x} {y} 130 90\nflags =  parlanguage 0\n'
              + wires + 'color 0.28 0.48 0.47 \nend\n')

    def dat(key, text, x=0, y=0):
        if prefix + key + '.n' not in items:
            node(key, 'DAT:text', x, y)
            write(key + '.parm', dat_parm)
        body = text.encode('utf-8')
        write(key + '.text', header + struct.pack('>I', len(body)) + body)

    life = lifecycle(read('book_lifecycle'))
    keys = change(read('chapter_keys'), "'3', '4', 'o'",
                  "'3', '4', '5', 'f2', 'left', 'right', '0', 'o'")
    host = change(read('ct5_host'), '        if not focused:return False,0,False',
                  "        if not focused:return False,0,False\n"
                  "        if getattr(self,'music_menu',False):return True,0,False")
    compile(host, 'ct5_host', 'exec')
    dat('ct5_host', host)
    mesh = '\n'.join(source(p) for p in
                     (ROOT / 'src/tdmotion/sump.py', SUMP / 'props.py', SUMP / 'wardens.py',
                      SUMP / 'night.py', SUMP / 'mesh.py'))
    for key, text in [('book_lifecycle', life), ('chapter_keys', keys), ('sump_mesh', mesh)]:
        compile(text, key, 'exec')

    # Insert after uFestival's declaration, with paint order race / well / hero.
    island = change(read('island_pixel'), 'void main(){',
                    source(SUMP / 'gate.glsl') + '\nvoid main(){')
    island = change(island, '    ct5Pit(w);\n    traveller(w);',
                    '    ct5Pit(w);\n    sumpGate(w);\n    traveller(w);')
    keyboard = change(source(g / 'keyboard.parm'), 'n o 4"', 'n o 4 5 k f space g h u y"')
    switch = change(source(g / 'ct5_switch.n'), '2 \tct5_crossing\n',
                    '2 \tct5_crossing\n3 \tsump_scene\n')
    pixel = change(source(SUMP / 'scene.frag'), '// HUD', source(SUMP / 'hud.glsl'))
    vert = source(SUMP / 'material.vert')
    frag = source(SUMP / 'material.frag')

    dat('book_lifecycle', life)
    dat('chapter_keys', keys)
    dat('island_pixel', island)
    write('keyboard.parm', keyboard)
    dat('sump_mesh', mesh, 2900, 2360)
    dat('sump_vert', vert, 2900, 2200)
    dat('sump_cat_vert', '#define SUMP_CAT\n' + vert, 2900, 2040)
    dat('sump_frag', frag, 2900, 1880)
    dat('sump_pixel', pixel, 2900, 1720)

    index = dict(line.split() for line in read('art_index').splitlines())

    def embed_asset(path, x):
        raw = (ROOT / path).read_bytes()
        if path.endswith('.png') and not raw.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError(f'Expected a PNG mask at {path}')
        digest = hashlib.sha256(raw).hexdigest()
        index[path] = digest
        dat('art_' + digest[:12], base64.b64encode(raw).decode('ascii'), x, 1030)

    node('sump_type', 'TOP:moviefilein', 2900, 1550)
    for i, (key, asset) in enumerate((('island_type', 'island'), ('sump_type', 'night_type'))):
        path = 'assets/sump/' + asset + '.png'
        embed_asset(path, -1600 + i * 150)
        write(key + '.parm', f'?\nfile 67108864 {path}\n?\n')
    embed_asset(MUSIC, -1300)
    embed_asset('assets/sump/music_panel.png', -1150)
    dat('art_index', '\n'.join(path + ' ' + digest for path, digest in index.items()))

    node('sump_bgm', 'CHOP:audiofilein', 2900, 1390)
    write('sump_bgm.parm', f'?\nfile 67108864 {MUSIC}\nplay 67108864 off\n'
          'playmode 67108864 sequential\nrepeat 67108864 on\nvolume 67108864 1\n?\n')
    node('sump_bgm_info', 'CHOP:info', 2900, 1230)
    write('sump_bgm_info.parm', '?\nop 67108864 sump_bgm\n?\n')
    node('sump_bgm_mix', 'CHOP:math', 3090, 1390, ('sump_bgm',))
    write('sump_bgm_mix.parm', '?\ngain 67108864 0.4\n?\n')
    node('sump_bgm_out', 'CHOP:audiodeviceout', 3280, 1390, ('sump_bgm_mix',))
    write('sump_bgm_out.parm', '?\nactive 67108864 off\ncookalways 67108864 on\n?\n')

    # Route all views through a bypass so a closed menu costs no GLSL pass.
    dat('music_pixel', source(SUMP / 'music.frag'), 2140, 80)
    node('music_type', 'TOP:moviefilein', 2140, 230)
    write('music_type.parm', '?\nfile 67108864 assets/sump/music_panel.png\n?\n')
    node('music_panel', 'TOP:glsl', 2340, 230, ('ct5_switch', 'music_type'))
    write('music_panel.parm', '?\npixeldat 67108864 music_pixel\noutputresolution 67108864 custom\n'
          'resolutionw 67108864 1280\nresolutionh 67108864 720\nresmult 67108864 off\n'
          'vec0name 67108864 uMusic\nvec1name 67108864 uSelection\n?\n')
    node('music_switch', 'TOP:switch', 2540, 400, ('ct5_switch', 'music_panel'))
    write('music_switch.parm', '?\nindex 67108864 0\n?\n')
    write('OUT_GAME.n', change(source(g/'OUT_GAME.n'), '0 \tct5_switch\n', '0 \tmusic_switch\n'))

    # Keep slots 2 and 3 free for the live render and data texture via par.tops.
    node('sump_scene', 'TOP:glsl', 3090, 1550, ('island_art', 'sump_type'))
    write('sump_scene.parm', '?\npixeldat 67108864 sump_pixel\noutputresolution 67108864 custom\n'
          'resolutionw 67108864 1280\nresolutionh 67108864 720\nresmult 67108864 off\n?\n')
    write('ct5_switch.n', switch)
    toc.write_bytes(('\n'.join(items) + '\n').encode('utf-8'))


def build(base, folder, bindir, *, name=NAME, transform=assemble):
    if not base.is_file():
        raise FileNotFoundError(base)
    folder.mkdir(parents=True, exist_ok=False)
    dest = folder / name
    shutil.copyfile(base, dest)
    result = subprocess.run([str(bindir / 'toeexpand.exe'), name], cwd=folder)
    if result.returncode not in (0, 1) or not (folder / (name + '.toc')).is_file():
        raise RuntimeError(f'Could not expand {base}')
    transform(folder, name)
    subprocess.run([str(bindir / 'toecollapse.exe'), name + '.toc'], cwd=folder, check=True)
    if not dest.stat().st_size or filecmp.cmp(dest, base, shallow=False):
        raise ValueError(f'Incomplete or unchanged {name}')
    print(dest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--bin', type=Path, default=Path('F:/TouchDesigner/bin'))
    args = parser.parse_args()
    build(args.base.resolve(), args.folder.resolve(), args.bin.resolve())
