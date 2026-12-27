"""Assemble the same single namespace used by the release Text DAT and tools."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SUMP=ROOT/'touchdesigner/storybook/sump'
CORE=('props','wardens','night','foundry','masonry','mesh','marches','highland','court','tidehall','duels','pilgrimage','court_pose','vow_pose','portrait')


def runtime(extra=()):
    files=[ROOT/'src/tdmotion/sump.py']+[SUMP/(name+'.py') for name in CORE+tuple(extra)]
    return '\n'.join(file.read_text(encoding='utf-8-sig') for file in files)


def load(extra=()):
    import types
    module=types.ModuleType('sump_mesh')
    exec(compile(runtime(extra),'sump_mesh','exec'),module.__dict__)
    return module
