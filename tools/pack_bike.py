"""Build the five-stop island from the standalone Sump release.

    python tools/pack_bike.py Lantern_Sump.toe dist/unified
"""
import argparse
import base64
import hashlib
from pathlib import Path
import struct

from pack_sump import ROOT, build, change, source

BIKE = ROOT / 'touchdesigner/storybook/bike'
NAME = 'Lantern_Unified.toe'


def lifecycle(text):
    text = change(text, '_campaign = SumpCampaign(parent())', '_campaign = BikeCampaign(parent())')
    text = change(text, 'self.level=None\n        self.enter_sump()',
                  'self.level=None\n        self.in_sump=False')
    text = change(text, 'def onFrameEnd(frame):',
                  'def onFrameEnd(frame):\n    if _campaign is not None and _campaign.bike is not None:\n        return')
    text = '\n'.join((text, source(BIKE/'controls.py'), source(BIKE/'stage.py')))
    compile(text, 'book_lifecycle', 'exec')
    return text


def assemble(folder, name):
    prefix = 'project1/knight_game/'
    g = folder / (name+'.dir') / prefix
    toc = folder / (name+'.toc')
    files = source(toc).splitlines()
    header = (g/'book_callbacks.text').read_bytes()[:23]

    def write(key, data):
        (g/key).write_bytes(data.encode() if isinstance(data, str) else data)
        if prefix+key not in files:
            files.insert(files.index('.application'), prefix+key)

    def node(key, kind, x, y, params, inputs=()):
        wires = ''
        if inputs:
            wires = 'inputs\n{\n' + ''.join(f'{i} \t{n}\n' for i,n in enumerate(inputs)) + '}\n'
        write(key+'.n', f'{kind}\ntile {x} {y} 130 90\nflags =  parlanguage 0\n'
              + wires + 'color 0.24 0.51 0.46 \nend\n')
        write(key+'.parm', '?\n'+params+'\n?\n')

    def read_dat(key):
        return (g/(key+'.text')).read_bytes()[27:].decode()

    def dat(key, text, x=0, y=0):
        if prefix+key+'.n' not in files:
            node(key, 'DAT:text', x, y, 'language 67108864 text')
        data = text.encode()
        write(key+'.text', header + struct.pack('>I',len(data)) + data)

    dat('book_lifecycle', lifecycle(read_dat('book_lifecycle')))
    island = change(read_dat('island_pixel'), 'void main(){',
                    source(BIKE/'stand.glsl')+'\nvoid main(){')
    dat('island_pixel', change(island, '    traveller(w);',
                              '    cycleStand(w);\n    traveller(w);'))
    index = dict(line.split() for line in read_dat('art_index').splitlines())
    old = 'art_' + index.pop('assets/sump/island.png')[:12]
    for suffix in ('.n','.parm','.text'):
        files.remove(prefix+old+suffix)
    for i, (key, path) in enumerate((('island_type','assets/bike/island.png'),
                                      ('bike_ticket','assets/bike/ticket.png'))):
        data = (ROOT/path).read_bytes()
        if not data.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError(f'Missing PNG, check Git LFS: {path}')
        digest = hashlib.sha256(data).hexdigest()
        index[path] = digest
        dat('art_'+digest[:12], base64.b64encode(data).decode(), -1600+i*160, 1180)
        if key == 'island_type':
            write(key+'.parm', f'?\nfile 67108864 {path}\n?\n')
        else:
            node(key, 'TOP:moviefilein', 1760, -50, f'file 67108864 {path}')
    dat('art_index', '\n'.join(k+' '+v for k,v in index.items()))

    node('bike_nyc', 'TOP:webrender', 1760, 100,
         'active 67108864 off\nurl 67108864 https://bikenyc.netlify.app/?gl=1\n'
         'outputresolution 67108864 custom\nresolutionw 67108864 960\nresolutionh 67108864 540\n'
         'resmult 67108864 off\nmaxrenderrate 67108864 60\nnumbuffers 67108864 3\n'
         'alwayscook 67108864 off\nautorestart 67108864 off')
    node('bike_status', 'DAT:info', 1580, 100, 'op 67108864 bike_nyc')
    dat('bike_pixel', source(BIKE/'ticket.frag'), 1940, -50)
    node('bike_screen', 'TOP:glsl', 1940, 100,
         'pixeldat 67108864 bike_pixel\noutputresolution 67108864 custom\n'
         'resolutionw 67108864 1280\nresolutionh 67108864 720\nresmult 67108864 off\n'
         'vec0name 67108864 uBike\nvec1name 67108864 uPulse', ('bike_nyc', 'bike_ticket'))
    write('ct5_switch.n', change(source(g/'ct5_switch.n'), '3 \tsump_scene\n',
                                 '3 \tsump_scene\n4 \tbike_screen\n'))
    toc.write_bytes(('\n'.join(files)+'\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--bin', type=Path, default=Path('F:/TouchDesigner/bin'))
    args = parser.parse_args()
    build(args.base.resolve(), args.folder.resolve(), args.bin.resolve(), name=NAME, transform=assemble)
