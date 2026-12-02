"""Run install_game(op('/project1/knight_game'), Path(repo)) in AnimatedDoors."""
from pathlib import Path


def install_game(g, repo):
    repo = Path(repo)
    authored = repo / 'touchdesigner' / 'storybook'

    def operator(optype, name):
        node = g.op(name)
        return node if node is not None else g.create(optype, name)

    def text_node(name, source):
        node = operator(textDAT, name)
        node.text = source
        return node

    def assign(par, value):
        par.mode = ParMode.CONSTANT
        par.val = value

    # Keep the former campaign for its material/mesh factory. Only the book lifecycle drives play.
    legacy = g.op('game_lifecycle')
    legacy.par.active = False
    original = legacy.module
    original._blade_nodes = original.setup_blade(g)

    movement = (repo / 'src/tdmotion/knight_game.py').read_text(encoding='utf-8')
    game = (repo / 'src/tdmotion/storybook.py').read_text(encoding='utf-8')
    import_line = 'from .knight_game import Game, Input, STEP, approach, segment_distance'
    if game.count(import_line) != 1:
        raise ValueError('Unexpected storybook movement imports; check the embedded dependency.')
    game = game.replace(import_line, '# Shared movement definitions are embedded above.')
    text_node('book_callbacks', '\n'.join((movement, game, (authored / 'adapter.py').read_text(encoding='utf-8'))))
    game_state = g.op('game_state')
    game_state.par.callbacks = 'book_callbacks'
    g.op('keyboard').par.keys = 'a d w s z x c r v j k l'
    game_state.cook(force=True)

    cam = operator(cameraCOMP, 'book_camera')
    cam.par.projection = 'ortho'
    cam.par.tx, cam.par.ty, cam.par.tz = 0., 2.25, 20.
    cam.par.orthowidth = 20.
    # Each moving figure is a separate paper cutout with its own fold line.
    layers = (
        ('book_actors', 'knight_asset equipped_weapon equipped_weapon_ink weapon_grip '
                        'weapon_forearm slash dash_streak'),
        ('book_guardian_actor', 'boss_rig'),
        ('book_moon_actor', 'flyingBlade*'),
    )
    for index, (layer, geometry) in enumerate(layers):
        render = operator(renderTOP, layer)
        render.nodeX, render.nodeY = 430, 220-index*120
        render.par.camera = cam.path
        render.par.geometry = geometry
        render.par.resolutionw, render.par.resolutionh = 1280, 720
        render.par.antialias = 'aa2'
        for name in ('bgcolorr', 'bgcolorg', 'bgcolorb', 'bgalpha'):
            par = getattr(render.par, name, None)
            if par is not None:
                assign(par, 0.)

    guardian = g.op('boss_rig')
    # The duplicated FBX COMP retains the game skeleton but its importer has
    # no geometry table after a cold open. Share the original FBX import data.
    source_rig = op('/project1/Y_Bot')
    for name in ('Alpha_Joints', 'Alpha_Surface'):
        mesh = guardian.op(name + '/mesh')
        mesh.par.parent = source_rig
        mesh.par.reload.pulse()
        mesh.cook(force=True)
        if not mesh.numPoints:
            raise RuntimeError('Missing guardian mesh ' + mesh.path)
    assign(guardian.par.render, True)
    assign(guardian.par.tx, 5.35)
    assign(guardian.par.ty, 1.50)
    assign(guardian.par.tz, -.55)
    for name in ('sx', 'sy', 'sz'):
        assign(getattr(guardian.par, name), .012)
    for side in ('Left', 'Right'):
        for part in ('Arm', 'ForeArm'):
            segment = side + part
            bone = guardian.op('mixamorig_' + segment)
            for axis in ('rx', 'ry', 'rz'):
                getattr(bone.par, axis).expr = (
                    "op('/project1/knight_game/book_callbacks').module."
                    "paper_rotation(%r, %r)" % (segment, axis))
    paper = text_node('book_guardian_fragment', (authored / 'guardian.frag').read_text(encoding='utf-8'))
    for name in ('boss_Alpha_Joints_mat', 'boss_Alpha_Surface_mat'):
        g.op(name).par.pdat = paper.path

    lifecycle = operator(executeDAT, 'book_lifecycle')
    lifecycle.par.active = False
    lifecycle.text = (authored / 'lifecycle.py').read_text(encoding='utf-8')
    lifecycle.par.start = True
    lifecycle.par.framestart = True
    lifecycle.par.active = True
    return g.op('book_actors')
