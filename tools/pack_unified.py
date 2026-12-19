"""Rebuild the shared island using the compact Sprint project, Orbit and Dragon sources."""
import argparse
import hashlib
import runpy
import shutil
import struct
import subprocess
from pathlib import Path

import pack_dragon
from pack_festival import TD

SPRINT = '89c1cf9e26d729c205b18f730c12e4ee7b4e83eeb918c7e3c10a279c60b6409c'
NAME = 'Lantern_Unified.toe'


def change(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Unexpected Sprint graph or DAT version: {old!r}')
    return text.replace(old, new)


def install_orbit(folder, name):
    hooks = runpy.run_path(str(TD/'orbit/bind.py'))
    prefix = 'project1/knight_game/'
    g = folder/(name+'.dir')/prefix
    toc = folder/(name+'.toc')
    items = toc.read_text().splitlines()

    def write(key, value):
        (g/key).write_bytes(value.encode() if isinstance(value, str) else value)
        if prefix+key not in items:
            items.insert(items.index('.application'), prefix+key)

    def read_dat(key):
        return (g/(key+'.text')).read_bytes()[27:].decode()

    def dat(key, source):
        header = (g/'ct5_host.text').read_bytes()[:23]
        data = source.encode()
        write(key+'.text', header+struct.pack('>I',len(data))+data)

    def node(key, kind, x, y, inputs=(), parm='', source=None):
        wire = ''
        if inputs:
            wire = 'inputs\n{\n'+''.join(f'{i} \t{op}\n' for i,op in enumerate(inputs))+'}\n'
        write(key+'.n', f'{kind}\ntile {x} {y} 130 90\nflags =  parlanguage 0\n'
              +wire+'color 0.2 0.55 0.42 \nend\n')
        write(key+'.parm', '?\n'+parm+'\n?\n')
        if source is not None:
            dat(key, source)

    hooks['add_screen'](node)
    dat('ct5_host', hooks['connect_host'](read_dat('ct5_host'), change))
    dat('book_lifecycle', hooks['connect_campaign'](read_dat('book_lifecycle'), change))
    params, shader = hooks['connect_island']((g/'island_scene.parm').read_text(),
                                               read_dat('island_pixel'), change)
    write('island_scene.parm', params)
    dat('island_pixel', shader)
    write('ct5_switch.n', change((g/'ct5_switch.n').read_text(),
                                 '1 \tct5_video\n', '1 \tct5_video\n2 \tct5_crossing\n'))
    toc.write_bytes(('\n'.join(items)+'\n').encode())


def build(base, folder, bindir):
    if hashlib.sha256(base.read_bytes()).hexdigest() != SPRINT:
        raise ValueError('Expected Lantern_CT5.toe from 1c2d88d. Check Git LFS and input version.')
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(base,folder/NAME)
    result = subprocess.run([str(bindir/'toeexpand.exe'),NAME], cwd=folder)
    if result.returncode not in (0,1) or not (folder/(NAME+'.toc')).is_file():
        raise RuntimeError('Could not expand Sprint')
    install_orbit(folder, NAME)
    pack_dragon.assemble(folder, NAME, unified=True)
    subprocess.run([str(bindir/'toecollapse.exe'),NAME+'.toc'], cwd=folder,check=True)
    if (folder/NAME).stat().st_size <= base.stat().st_size:
        raise ValueError('Incomplete compact TD archive')
    print(folder/NAME)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--bin',type=Path,default=Path('F:/TouchDesigner/bin'))
    opts = parser.parse_args()
    build(opts.base.resolve(),opts.folder.resolve(),opts.bin.resolve())
