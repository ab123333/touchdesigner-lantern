"""Demand fresh camera packets for the book without running a character rig."""
import json
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


_feedback = Feedback()
_port = None
_next_report = 0.


def onStart():
    # Browser hand packets from a previous session must never operate the paper mechanisms.
    camera = op('/project1/MediaPipe')
    if camera is not None:
        camera.unstore('hand_pose_arrived')
    Path(project.folder, '.runtime').mkdir(exist_ok=True)
    run("args[0].openViewer()", parent().op('PLAY'), delayFrames=45)


def onFrameStart(frame):
    g = parent()
    if not g.op('dash_state').cookedThisFrame:
        g.op('dash_state').cook(force=True)
    legacy = g.op('game_lifecycle').module
    if not legacy._blade_nodes:
        legacy._blade_nodes = [g.op('flyingBlade' + str(i)) for i in range(9)]
    hero = g.op('book_callbacks').module._game
    legacy.draw_blade(hero)


def onFrameEnd(frame):
    global _port, _next_report
    source = op('/project1/MediaPipe')
    port = int(source.op('webserver1').par.port.eval())
    if port != _port:
        # The bundled browser may retain the port chosen by a previous TD instance.
        browser = source.op('webBrowser1')
        old = urlsplit(str(browser.par.Address.eval()))
        query = dict(parse_qsl(old.query, keep_blank_values=True))
        query.update(Detectgestures='1', Gnumhands='1', Detectposes='0')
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
        arrived = source.fetch('hand_pose_arrived', None)
        if _campaign.current in (1,2):
            state = _campaign.states[_campaign.current]
            record = dict(project=project.name, phase=int(state['phase'][0]), camera=float(state['camera'][0]))
            filename = ('little_folk.json','night_watch.json')[_campaign.current-1]
            Path(project.folder,'.runtime',filename).write_text(json.dumps(record), encoding='utf-8')
        state = parent().op('game_state')
        planks=(_campaign.models[_campaign.current]._game.planks if _campaign.current in (0,1) else None)
        report = dict(project=project.name, timestamp=time.time(), chapter=_campaign.current,
                      hand_packet_age=now-arrived if arrived is not None else None,
                      planks=planks.mask if planks else 0,
                      building=bool(planks and planks.active),
                      last_rumble=_campaign.last_rumble, controller=_campaign.connected,
                      hand_visible=(bool(planks.visible and not planks.manual) if planks and planks.active else
                                    _campaign.island.fair.visible if _campaign.current==3 else
                                    bool(_campaign.states[2]['camera'][0]) if _campaign.current==2 else
                                    bool(state['fingers'][0]) if _campaign.current==0 else False),
                      stall=_campaign.island.fair.mode, seals=_campaign.island.fair.seals,
                      saved=not _campaign.save.failed, audio=_campaign.audio.status, held_piece=int(state['held_piece'][0]),
                      page=int(state['page'][0]), rumble_output=_feedback.status)
        try:
            Path(project.folder, '.runtime', 'gesture_health.json').write_text(json.dumps(report), encoding='utf-8')
        except OSError:
            pass


def onExit():
    _feedback.shutdown()
    if _campaign is not None and _campaign.save.failed:
        _campaign.save.sync(_campaign.island, force=True)
