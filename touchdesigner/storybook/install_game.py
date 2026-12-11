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

    # Keep the former campaign for its material/mesh factory. Only the book lifecycle drives play.
    legacy = g.op('game_lifecycle')
    legacy.par.active = False
    original = legacy.module
    original._blade_nodes = original.setup_blade(g)
    root = g.parent()
    root.op('retarget_lifecycle').par.active = False
    for name in ('book_guardian_actor', 'boss_rig', 'boss_Alpha_Joints_mat',
                 'boss_Alpha_Surface_mat', 'book_guardian_fragment'):
        old = g.op(name)
        if old is not None:
            old.destroy()
    slots = g.op('art_slots')
    for row in slots.rows()[1:]:
        if row[1].val == 'boss_rig':
            row[3].val = '0'
    # The source Mixamo archive is retained in the editor, outside the live game.
    source_rig = root.op('Y_Bot')
    source_rig.op('exportAnim').export = False
    source_rig.par.render = False
    source_rig.viewer = False
    source_rig.allowCooking = False
    for name in ('script1','hand_retarget','filter1','null_retarget'):
        root.op(name).viewer = False
    camera = root.op('MediaPipe')
    camera.par.Gnumhands = 1
    camera.par.Detectgestures = True
    camera.par.Detectposes = False

    movement = (repo / 'src/tdmotion/knight_game.py').read_text(encoding='utf-8')
    game = (repo / 'src/tdmotion/storybook.py').read_text(encoding='utf-8')
    import_line = 'from .knight_game import Game, Input, STEP, approach, segment_distance'
    if game.count(import_line) != 1:
        raise ValueError('Unexpected storybook movement imports; check the embedded dependency.')
    game = game.replace(import_line, '# Shared movement definitions are embedded above.')
    text_node('book_callbacks', '\n'.join((movement, game, (authored / 'adapter.py').read_text(encoding='utf-8'))))
    game_state = g.op('game_state')
    game_state.par.callbacks = 'book_callbacks'
    g.op('keyboard').par.keys = 'a d w s z x c r v e'
    game_state.cook(force=True)

    cam = operator(cameraCOMP, 'book_camera')
    cam.par.projection = 'ortho'
    cam.par.tx, cam.par.ty, cam.par.tz = 0., 2.25, 20.
    cam.par.orthowidth = 20.
    # Each moving figure is a separate paper cutout with its own fold line.
    layers = (
        ('book_actors', 'knight_asset equipped_weapon equipped_weapon_ink weapon_grip '
                        'weapon_forearm slash dash_streak'),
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
                par.val = 0.

    lifecycle = operator(executeDAT, 'book_lifecycle')
    lifecycle.par.active = False
    lifecycle.text = '\n'.join((authored / name).read_text(encoding='utf-8')
                               for name in ('feedback.py', 'lifecycle.py'))
    lifecycle.par.exit = True
    lifecycle.par.start = True
    lifecycle.par.framestart = True
    lifecycle.par.frameend = True
    lifecycle.par.active = True
    return g.op('book_actors')
