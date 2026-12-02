"""Execute DAT callbacks for the book. The original tracking lifecycle runs at /project1."""


def onStart():
    # Browser pose packets from a previous session must never operate the paper mechanisms.
    camera = op('/project1/MediaPipe')
    if camera is not None:
        camera.unstore('retarget_pose_arrived')
        camera.unstore('hand_pose_arrived')
    run("args[0].openViewer()", parent().op('PLAY'), delayFrames=45)


def onFrameStart(frame):
    g = parent()
    g.op('game_state').cook(force=True)
    hand = op('/project1/hand_retarget')
    if hand is not None and not hand.cookedThisFrame:
        hand.cook(force=True)
    if not g.op('dash_state').cookedThisFrame:
        g.op('dash_state').cook(force=True)
    legacy = g.op('game_lifecycle').module
    if not legacy._blade_nodes:
        legacy._blade_nodes = [g.op('flyingBlade' + str(i)) for i in range(9)]
    legacy.draw_blade(g.op('book_callbacks').module._game)
