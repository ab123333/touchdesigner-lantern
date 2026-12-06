"""Exercise the live hand receiver, Script CHOP and rendered spread using synthetic landmarks."""
import json
import math
import time
from pathlib import Path

import numpy as np


def verify():
    game = op('/project1/knight_game')
    source = op('/project1/MediaPipe')
    raw = source.op('hand_results')
    receive = source.op('webserver1_callbacks').module.onWebSocketReceiveText
    module = game.op('book_callbacks').module
    previous = module._game, module._hand, raw.text, source.fetch('hand_pose_arrived', None)
    folder = Path(project.folder, '.runtime')
    folder.mkdir(exist_ok=True)

    def sample(x, y, gap, present=True):
        points = [dict(x=x, y=y) for _ in range(21)]
        points[0]['y'], points[9]['y'] = y+.14, y+.04
        points[4]['x'], points[8]['x'] = x-gap/2, x+gap/2
        packet = dict(gestureResults=dict(landmarks=[points] if present else []),
                      resolution=dict(width=1280, height=720))
        receive(source.op('webserver1'), None, json.dumps(packet))
        # TD's Windows monotonic clock can give one timestamp to two fixtures in a single cook.
        module._hand.arrival = None
        module._last_frame = None
        game.op('game_state').cook(force=True)
        return module._channels.copy()

    def render(label):
        game.op('book_spread').cook(force=True)
        game.op('book_folio').cook(force=True)
        out = game.op('OUT_GAME')
        out.cook(force=True)
        out.save(str(folder / ('pinch_' + label + '.png')))
        return out.numpyArray(delayed=False).copy()

    try:
        module._game, module._hand = module.StorybookGame(), module.CameraHand()
        # Invert the production near camera for the red star and green flower centers.
        focus = 3.03 * math.tanh(.42*(module._game.x+.82))
        factor = 1.-.45*.011
        y = 1.-.165-(.41+.037-.45*.29)/(5.9625*factor)
        for index, px in enumerate((-4.8,1.65)):
            x = .5+(px-focus)/(10.6*factor)
            sample(x,y,.045,present=False)
            a = sample(x,y,.045)
            assert a['fingers'] and a['hover_piece']==index and a['held_piece']==-1, (index, x, y, a['fingers'], a['thumb_x'], a['hover_piece'], a['held_piece'])
            if index==0:
                baseline = render('open')
            b = sample(x,y,.008)
            assert b['pinch'] and b['held_piece']==index
            c = sample(x-.04,y-.24,.008)
            assert c['held_piece']==index and c['piece%d_y'%index]>1.3
            if index==0:
                dragged = render('lift')
                # Pixel readback uses OpenGL's lower-left origin.
                cx, cy = int((x-.04)*1280), int((1.-y+.24)*720)
                window = np.s_[cy-40:cy+40,cx-40:cx+40,:3]
                assert np.abs(dragged[window]-baseline[window]).mean()>.04
            released = sample(x-.04,y-.24,.045,present=index==0)
            assert released['held_piece']==-1 and released['fingers']==(index==0)
        source.store('hand_pose_arrived',time.monotonic()-1.)
        assert module._hand.read(source,time.monotonic()) is None
        return 'Both pieces passed hover, pickup, drag and release; verified rendered lift and tracking loss.'
    finally:
        module._game, module._hand, raw.text, stamp = previous
        if stamp is None:
            source.unstore('hand_pose_arrived')
        else:
            source.store('hand_pose_arrived',stamp)
        module._last_frame = None
        game.op('game_state').cook(force=True)


print(verify())
