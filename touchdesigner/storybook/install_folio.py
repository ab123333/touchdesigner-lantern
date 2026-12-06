"""Build the book compositor in a copy of Lantern_AnimatedDoors.toe and embed its shaders."""
from pathlib import Path


def install_folio(game, repo):
    repo = Path(repo)
    sources = repo / "touchdesigner/storybook"

    def node(kind, name, x, y):
        existing = game.op(name)
        n = existing if existing is not None else game.create(kind, name)
        n.nodeX, n.nodeY = x, y
        return n

    def image_reader(name, filename, y):
        path = "assets/storybook/" + filename
        if not (repo / path).is_file():
            raise FileNotFoundError(path)
        n = node(moviefileinTOP, name, 680, y)
        n.par.file = path
        n.par.play = True
        return n

    def shader(name, filename, inputs, uniforms, x, y):
        n = node(glslTOP, name, x, y)
        source = node(textDAT, name + "_pixel", x, y - 120)
        source.text = (sources / filename).read_text(encoding="utf-8")
        n.par.pixeldat = source.path
        n.par.outputresolution = 'custom'
        n.par.resolutionw, n.par.resolutionh, n.par.resmult = 1280, 720, False
        # TD 2023 exposes three cable connectors. Remaining samplers follow
        # those connectors through the GLSL TOP's additional TOPs parameter.
        count = min(len(inputs), n.maxInputs)
        n.setInputs(inputs[:count])
        n.par.tops = " ".join(top.path for top in inputs[count:])
        n.seq.vec.numBlocks = len(uniforms)
        for idx, (uniform, fields) in enumerate(uniforms):
            getattr(n.par, 'vec%dname' % idx).val = uniform
            for axis, channel in zip('xyzw', fields):
                par = getattr(n.par, 'vec%dvalue%s' % (idx, axis))
                if isinstance(channel, str):
                    par.expr = "float(op('game_state')[%r][0])" % channel
                else:
                    par.mode = ParMode.CONSTANT
                    par.val = channel
        return n

    plates = [image_reader("book_plate_" + short, "folio_" + short + ".png", 70-i*130)
              for i, short in enumerate(("lantern", "tide", "bells"))]
    actor = game.op("book_actors")
    actor.nodeX, actor.nodeY = 680, 225
    layers = [actor] + plates + [game.op("book_moon_actor")]
    art = shader("book_spread", "book.frag", layers, [
        ("uBook", ("page","next_page","turn","book_time")),
        ("uAction", ("pose_charge","mask","objective_flash","goal_ready")),
        ("uStage", ("bridge","bell_high","finished","pose_active")),
        ("uCast", ("x","y","camera_settle","target_x")),
        ("uPieces", ("piece0_x","piece0_y","piece1_x","piece1_y")),
        ("uGrip", ("fingers","pinch","hover_piece","held_piece")),
        ("uBlade", ("blade_x","blade_y","blade_phase",0.0)),
        ("uWay", ("door_age","last_lamp","lamp_near","target_x")),
    ], 910, 120)
    lettering = image_reader("book_lettering", "lettering.png", -365)
    hud = shader("book_folio", "folio.frag", [art, lettering], [
        ("uPage", ("page","mask","goal_ready","finished")),
        ("uPose", ("camera_tracking","pose_active","pose_charge","bell_high")),
        ("uTips", ("thumb_x","thumb_y","index_x","index_y")),
        ("uGrip", ("fingers","pinch","hover_piece","held_piece")),
        ("uPlay", ("connected","turn","camera_settle","book_time")),
    ], 1130, 120)
    output = game.op("OUT_GAME")
    output.inputConnectors[0].connect(hud)
    output.nodeX, output.nodeY = 1350, 120
    game.op("PLAY").par.top = output.path
    game.parent().par.top = output.path
    op("/perform").par.winop = game.op("PLAY").path
    output.cook(force=True)
    return output
