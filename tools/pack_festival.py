"""Build the embedded campaign from the current .toe, preserving the user's TD graph.
python tools/pack_festival.py <input.toe> <new-empty-output-dir> [--bin F:/TouchDesigner/bin]
The output is a separate copy. Windows, TD 2023.11600.
"""
import argparse
import base64
import hashlib
from pathlib import Path
import shutil
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TD = ROOT/'touchdesigner/storybook'
SRC = ROOT/'src/tdmotion'


def assemble(folder, name):
    toc = folder/(name+'.toc')
    prefix = 'project1/knight_game/'
    g = folder/(name+'.dir')/prefix
    items = toc.read_text().splitlines()

    def write(key, value):
        (g/key).write_bytes(value.encode() if isinstance(value,str) else value)
        if prefix+key not in items:
            items.insert(items.index('.application'),prefix+key)

    def dat(key, body, x=0, y=0):
        if prefix+key+'.n' not in items:
            write(key+'.n', f'DAT:text\ntile {x} {y} 130 90\nflags =  parlanguage 0\ncolor 0.55 0.55 0.55 \nend\n')
            write(key+'.parm',(g/'book_callbacks.parm').read_bytes())
        data=body.encode()
        write(key+'.text',(g/'book_callbacks.text').read_bytes()[:23]+struct.pack('>I',len(data))+data)

    def source(file):
        path = (SRC if file in ('planks.py','primer.py','attic.py','tactile.py','fair.py','island.py','bindery_motion.py','bindery_rig.py') else TD)/file
        return path.read_text(encoding='utf-8-sig').replace('from .fair import Fair\n','')

    life='\n'.join(source(k) for k in ('feedback.py','lifecycle.py','campaign_assets.py',
                    'fair.py','island.py','tactile.py','chimes.py','bindery_motion.py','bindery_rig.py',
                    'bindery_stage.py','lantern_room/stage.py','chapters.py'))
    compile(life,'book_lifecycle','exec')
    dat('book_lifecycle',life)
    def read_dat(key):
        return (g/(key+'.text')).read_bytes()[27:].decode()
    # Keep the original MediaPipe reader and the practice game's fixed-step base.
    # Swap the course as a unit, so a second build never duplicates the classes.
    book = read_dat('book_callbacks')
    start = book.index('"""Screen-space picking') if '"""Screen-space picking' in book else book.index('"""Single continuous practice')
    tail = book.index('_hand = CameraHand()', start)
    book = book[:start]+source('planks.py')+'\n'+source('primer.py')+'\n'+book[tail:]
    book = book.replace('result.update(_game._pieces.update(hand, result, dt))',
                        'result.update(_game._pieces.update(None if _game.planks.active else hand, result, dt))')
    for key,body in [('book_callbacks',book),('folk_callbacks',source('planks.py')+'\n'+source('attic.py'))]:
        compile(body,key,'exec')
        dat(key,body)
    dat('chapter_pixel',source('chapter_turn.frag').replace('void main()',source('assembly.glsl')+'\nvoid main()'))
    folk=(g/'folk_scene.parm').read_text()
    if 'uJoin' not in folk:
        write('folk_scene.parm',folk.rstrip().removesuffix('?')+'vec5name 67108864 uJoin\n?\n')
    room='\n'.join(source('lantern_room/'+s+'.py') for s in
                   ('model','warden','bearer','sanctum','props','motion','sop'))
    compile(room,'lantern_assembly','exec')
    dat('lantern_assembly',room,1070,2220)
    dat('lantern_set_vert',source('lantern_room/set.vert'),1070,2060)
    dat('lantern_player_vert',source('lantern_room/player.vert'),1070,1900)
    dat('lantern_finish',source('lantern_room/finish.frag'),1070,1740)
    cuts=source('lantern_room/keeper.py')
    compile(cuts,'keeper_patterns','exec')
    dat('keeper_patterns',cuts,1960,2220)
    dat('lantern_keeper_vert',source('lantern_room/keeper.vert'),1960,2060)
    dat('keeper_paint',source('lantern_room/keeper.frag'),1960,1900)
    paper=source('lantern_room/paper.frag').replace('// SHADOW PLAY',source('lantern_room/shoji.glsl'))
    dat('lantern_paper_pixel',paper,1070,1580)
    write('lantern_interior.n','TOP:moviefilein\ntile 1290 1580 130 90\nflags =  parlanguage 0\ncolor 0.32 0.42 0.48 \nend\n')
    write('lantern_interior.parm','?\nfile 67108864 assets/storybook/lantern_interior.png\n?\n')
    write('lantern_paper.n','TOP:glsl\ntile 1490 1580 130 90\nflags =  parlanguage 0\ninputs\n{\n0 \tlantern_interior\n1 \tcat_attic\n}\ncolor 0.2 0.55 0.42 \nend\n')
    write('lantern_paper.parm','?\npixeldat 67108864 lantern_paper_pixel\noutputresolution 67108864 custom\n'
          'resolutionw 67108864 1280\nresolutionh 67108864 720\nresmult 67108864 off\n'
          'vec0name 67108864 uKnight\nvec1name 67108864 uStage\nvec2name 67108864 uLight\n'
          'vec3name 67108864 uMeta\nvec4name 67108864 uCenter\n?\n')
    # The keeper's material also reads the original folk_room drawing.
    scene=(g/'folk_scene.n').read_text()
    write('folk_scene.n',scene[:scene.index('inputs')]+'inputs\n{\n0 \tfolk_lettering\n1 \tlantern_paper\n}\n'+scene[scene.index('color '):])
    dat('chapter_keys',source('lantern_room/shortcuts.py'),1790,2060)
    for node, file in (('book_spread_pixel','school.frag'), ('folk_pixel','lantern_room/compose.frag'),
                        ('night_pixel','parade.frag'), ('bindery_pixel','bindery.frag'),
                        ('coat_pixel','bindery_skin.frag')):
        dat(node,source(file))
    island=source('island.frag')
    if 'fairStalls(w);' not in island:
        island=island.replace('    traveller(w);','    fairStalls(w);\n    traveller(w);')
    dat('island_pixel',island.replace('void main()',source('stalls.glsl')+'\nvoid main()'))
    write('keyboard.parm',(g/'keyboard.parm').read_text().replace('3 b"','3 b q n"').replace('3 b q n"','3 b q n o"'))
    write('island_type.parm','?\nfile 67108864 assets/storybook/workshop_type.png\n?\n')
    write('fair_art.n','TOP:moviefilein\ntile 850 1500 130 90\nflags =  parlanguage 0\ncolor 0.2 0.55 0.42 \nend\n')
    write('fair_art.parm','?\nfile 67108864 assets/storybook/fair.png\n?\n')
    for name, start, uniforms in [('island_scene',4,['uFestival']),
                             ('chapter_turn',3,['uFair','uValues','uEvent','uHand','uLedger','uGuide'])]:
        prm=(g/(name+'.parm')).read_text().rstrip().removesuffix('?')
        # GLSL TOP in 2023.11600 only restores the first three wired inputs.
        if 'tops 67108864' not in prm:
            prm+='tops 67108864 /project1/knight_game/fair_art\n'
        for i,key in enumerate(uniforms,start):
            if key not in prm:
                prm+=f'vec{i}name 67108864 {key}\n'
        write(name+'.parm',prm+'?\n')

    index = dict(line.split() for line in (g/'art_index.text').read_bytes()[27:].decode().splitlines())
    for num,fn in enumerate(('workshop_type.png','fair.png','lantern_materials.png','lantern_interior.png')):
        path = 'assets/storybook/'+fn
        raw=(ROOT/path).read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        old=index.get(path)
        index[path]=digest
        if old and old!=digest and old not in index.values():
            items[:]=[e for e in items if not e.startswith(prefix+'art_'+old[:12]+'.')]
        dat('art_'+digest[:12],base64.b64encode(raw).decode(),-1600+num*150,630)
    dat('art_index','\n'.join(path+' '+digest for path,digest in index.items()))
    for digest in index.values():
        for ext in ('.n','.parm','.text'):
            assert prefix+'art_'+digest[:12]+ext in items, (digest,ext)
    toc.write_bytes(('\n'.join(items)+'\n').encode())


def pack(folder, name, bindir):
    subprocess.run([str(bindir/'toecollapse.exe'), name+'.toc'], cwd=folder,check=True)
    if (folder/name).stat().st_size<200_000_000:
        raise ValueError('Incomplete TD archive')


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('base',type=Path)
    args.add_argument('folder',type=Path)
    args.add_argument('--bin',default=Path('F:/TouchDesigner/bin'),type=Path)
    options=args.parse_args()
    dest=options.folder.resolve()
    dest.mkdir(exist_ok=False,parents=True)
    name=options.base.name
    shutil.copyfile(options.base,dest/name)
    expansion = subprocess.run([str(options.bin/'toeexpand.exe'),name],cwd=dest)
    # This build of toeexpand returns 1 on a successful expansion.
    if expansion.returncode not in (0,1) or not (dest/(name+'.toc')).exists():
        raise RuntimeError('Could not expand campaign')
    assemble(dest,name)
    pack(dest,name,options.bin)
