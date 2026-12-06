"""Demand fresh camera packets for the book without running a character rig."""
import json
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


_feedback = Feedback()
_port = None
_next_report = 0.


def onStart():
    # Browser pose packets from a previous session must never operate the paper mechanisms.
    camera = op('/project1/MediaPipe')
    if camera is not None:
        camera.unstore('retarget_pose_arrived')
        camera.unstore('hand_pose_arrived')
    Path(project.folder, '.runtime').mkdir(exist_ok=True)
    run("args[0].openViewer()", parent().op('PLAY'), delayFrames=45)


def onFrameStart(frame):
    g = parent()
    g.op('game_state').cook(force=True)
    if not g.op('dash_state').cookedThisFrame:
        g.op('dash_state').cook(force=True)
    legacy = g.op('game_lifecycle').module
    if not legacy._blade_nodes:
        legacy._blade_nodes = [g.op('flyingBlade' + str(i)) for i in range(9)]
    hero = g.op('book_callbacks').module._game
    legacy.draw_blade(hero)
    _feedback.update(hero, bool(g.op('game_state')['connected'][0]))


def onFrameEnd(frame):
    global _port, _next_report
    source = op('/project1/MediaPipe')
    port = int(source.op('webserver1').par.port.eval())
    if port != _port:
        # The bundled browser may retain the port chosen by a previous TD instance.
        browser = source.op('webBrowser1')
        old = urlsplit(str(browser.par.Address.eval()))
        query = dict(parse_qsl(old.query, keep_blank_values=True))
        query.update(Detectgestures='1', Gnumhands='1', Detectposes='1')
        url = urlunsplit(('http', 'localhost:' + str(port), old.path, urlencode(query), ''))
        source.par.Mediapipeport = port
        if str(browser.par.Address.eval()) != url:
            browser.par.Address = url
        source.op('current_url').text = url
        _port = port
    renderer = source.op('webBrowser1/webrender1')
    if not renderer.cookedThisFrame:
        renderer.cook(force=True)
    now = time.monotonic()
    if now >= _next_report:
        _next_report = now + 2.
        state = parent().op('game_state')
        arrived = source.fetch('retarget_pose_arrived', None)
        report = dict(project=project.name, timestamp=time.time(),
                      pose_packet_age=now-arrived if arrived is not None else None,
                      hand_visible=bool(state['fingers'][0]), held_piece=int(state['held_piece'][0]),
                      tracked=bool(state['camera_tracking'][0]), active=bool(state['pose_active'][0]),
                      page=int(state['page'][0]), rumble_output=_feedback.status)
        try:
            Path(project.folder, '.runtime', 'gesture_health.json').write_text(json.dumps(report), encoding='utf-8')
        except OSError:
            pass


def onExit():
    _feedback.shutdown()
