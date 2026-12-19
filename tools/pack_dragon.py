"""Build the independent dragon theatre preview from Lantern_PaperTheatre_Hybrid.toe."""
import argparse
import base64
import hashlib
import shutil
import struct
import subprocess
from pathlib import Path
from pack_festival import ROOT, TD, SRC, pack

DRAGON = TD/'dragon_bell'


def source(path):
    return path.read_text(encoding='utf-8-sig')


def geometry():
    cuts = source(TD/'lantern_room/keeper.py')
    pieces = [source(TD/'lantern_room/model.py'), cuts[cuts.index('def triangulate'):cuts.index('def onCook')]]
    return '\n'.join(pieces+[source(DRAGON/(k+'.py')) for k in ('fanbridge','bell','theatre')])


def assemble(folder, name, *, unified=False):
    toc = folder/(name+'.toc')
    prefix = 'project1/knight_game/'
    g = folder/(name+'.dir')/prefix
    items = toc.read_text().splitlines()

    def write(key, data):
        (g/key).write_bytes(data.encode() if isinstance(data,str) else data)
        if prefix+key not in items:
            items.insert(items.index('.application'),prefix+key)

    def dat(key, body, x=0, y=0):
        if prefix+key+'.n' not in items:
            write(key+'.n',f'DAT:text\ntile {x} {y} 130 90\nflags =  parlanguage 0\ncolor 0.65 0.48 0.23 \nend\n')
            write(key+'.parm',(g/'book_callbacks.parm').read_bytes())
        data=body.encode()
        write(key+'.text',(g/'book_callbacks.text').read_bytes()[:23]+struct.pack('>I',len(data))+data)

    def read(key):
        return (g/(key+'.text')).read_bytes()[27:].decode()

    life=read('book_lifecycle')
    if '_campaign = Campaign(parent())' not in life or 'class LanternRoom' not in life:
        raise ValueError('Expected the original hybrid edition')
    campaign='UnifiedCampaign' if unified else 'DragonCampaign'
    life=life.replace('_campaign = Campaign(parent())',f'_campaign = {campaign}(parent())')
    life=life.replace("'album.json'", "'album-dragon.json'")
    life+='\n'+source(DRAGON/'sound.py')+'\n'+source(DRAGON/'stage.py')
    if unified:
        life+='\n'+source(TD/'orbit/unified.py')
    for key,body in [('book_lifecycle',life),('dragon_mesh',geometry()),
                     ('night_callbacks',source(SRC/'dragon_game.py')+'\n'+source(DRAGON/'callbacks.py'))]:
        compile(body,key,'exec')
        dat(key,body,2120,2360)
    keys=read('chapter_keys')
    if unified and "'4'" not in keys:
        raise ValueError('Missing CT5 shortcut')
    dat('chapter_keys',keys.replace("'o')", "'o', 'm', 'r', 'n', 'v')"))
    page=read('chapter_pixel')
    page=page[:page.index('// Preserve the 2:1')]+'vec3 page(sampler2D scene, vec2 uv, float index) {\n    '+page[page.index('return texture(scene,uv).rgb;'):]
    dat('chapter_pixel',page)
    island=read('island_pixel')
    hook='void stage(vec2 w){'
    assert hook in island and 'col=sampleArt(w);' in island
    island=island.replace(hook,source(DRAGON/'map.glsl')+'\n'+hook)
    dat('island_pixel',island.replace('col=sampleArt(w);','col=sampleArt(w);\n    dragonSign(w);'))
    vert=source(DRAGON/'material.vert')
    dat('dragon_vert',vert,2120,2200)
    dat('dragon_cat_vert','#define DRAGON_CAT\n'+vert,2120,2040)
    dat('dragon_frag',source(DRAGON/'material.frag'),2120,1880)
    dat('night_pixel',source(DRAGON/'scene.frag'))
    scene=(g/'night_scene.n').read_text()
    write('night_scene.n',scene[:scene.index('inputs')]+'inputs\n{\n0 \tdragon_valley\n1 \tdragon_type\n}\n'+scene[scene.index('color '):])
    write('night_scene.parm','?\npixeldat 67108864 night_pixel\noutputresolution 67108864 custom\n'
          'resolutionw 67108864 1280\nresolutionh 67108864 720\nresmult 67108864 off\n?\n')

    index = dict(line.split() for line in read('art_index').splitlines())
    for i,asset in enumerate(('valley','scales','dragon','type','map_type')):
        key='dragon_'+('source' if asset=='dragon' else asset)
        path='assets/dragon_bell/'+asset+'.png'
        if asset=='map_type':
            key='island_type'
            if unified:
                path='assets/dragon_bell/unified_type.png'
        else:
            write(key+'.n',f'TOP:moviefilein\ntile {2120+i*185} 1680 130 90\nflags =  parlanguage 0\ncolor 0.32 0.42 0.48 \nend\n')
        write(key+'.parm',f'?\nfile 67108864 {path}\n?\n')
        raw=(ROOT/path).read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        index[path]=digest
        dat('art_'+digest[:12],base64.b64encode(raw).decode(),-1600+i*150,870)
    dat('art_index','\n'.join(path+' '+digest for path,digest in index.items()))
    toc.write_bytes(('\n'.join(items)+'\n').encode())


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('base',type=Path)
    args.add_argument('folder',type=Path)
    args.add_argument('--bin',default=Path('F:/TouchDesigner/bin'),type=Path)
    options=args.parse_args()
    dest=options.folder.resolve()
    dest.mkdir(exist_ok=False,parents=True)
    name='Lantern_Dragon.toe'
    shutil.copyfile(options.base,dest/name)
    expansion = subprocess.run([str(options.bin/'toeexpand.exe'),name],cwd=dest)
    if expansion.returncode not in (0,1) or not (dest/(name+'.toc')).exists():
        raise RuntimeError('Could not expand hybrid edition')
    assemble(dest,name)
    pack(dest,name,options.bin)
