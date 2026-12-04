"""Run in a TD Text DAT. Simulate and render the campaign, then return to page one."""
import hashlib
import json
import math
from pathlib import Path
import time
import traceback
import uuid

import numpy as np


def write_receipt(path, document):
    temp = path.parent / ('.' + uuid.uuid4().hex + '.tmp')
    temp.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding='utf-8')
    for attempt in range(25):
        try:
            temp.replace(path)
            return
        except PermissionError:
            if attempt == 24:
                raise
            time.sleep(.04)


class BookPlaybackCheck:
    def __init__(self):
        self.g = op('/project1/knight_game')
        self.module = self.g.op('book_callbacks').module
        self.live_step = self.module.step_book
        self.output = self.g.op('OUT_GAME')
        self.chop = self.g.op('game_state')
        self.directory = Path(project.folder) / '.runtime'
        self.directory.mkdir(exist_ok=True)
        self.receipt = self.directory / 'book_verify.json'
        self.samples = {}
        self.thumbnails = {}
        self.current = None
        self.label = None
        self.started = time.time()
        self.checkpoints = self.route()

    def report(self, status, **extra):
        document = dict(status=status, project=project.name, started=self.started,
                        steps=self.samples, input='Simulated buttons and normalized pose landmarks',
                        source=self.output.path, **extra)
        write_receipt(self.receipt, document)

    def pose(self, gesture):
        # Front-facing synthetic MediaPipe landmarks exercise the live gesture interpreter.
        pts = [dict(x=.5, y=.5, visibility=1., presence=1.) for _ in range(33)]
        for index, x in ((11, .62), (12, .38)):
            pts[index].update(x=x, y=.46)
        if gesture == 'high':
            wrists = ((.68, .12), (.36, .80))
        elif gesture == 'low':
            wrists = ((.66, .91), (.34, .91))
        else:
            wrists = ((.86, .46), (.14, .46))
        for index, (x, y) in enumerate(wrists, start=15):
            pts[index].update(x=x, y=y)
        # Deliver a fixture through the same WebSocket callback that timestamps
        # real camera packets, then restore the live camera's input.
        source = op('/project1/MediaPipe')
        raw = source.op('pose_results')
        original = raw.text
        arrival = source.fetch('retarget_pose_arrived', None)
        receive = source.op('webserver1_callbacks').module.onWebSocketReceiveText
        reader = self.module.CameraPose()
        def send(people):
            packet = dict(poseResults=dict(landmarks=people), resolution=dict(width=1280, height=720))
            receive(source.op('webserver1'), None, json.dumps(packet))
            return time.monotonic()
        try:
            now = send([pts])
            tracked, raised, spread, low = reader.read(source, now)
            assert reader.read(source, now + .46) == (False, 0., 0., 0.)
            assert reader.read(source, send([])) == (False, 0., 0., 0.)
        finally:
            raw.text = original
            if arrival is None:
                source.unstore('retarget_pose_arrived')
            else:
                source.store('retarget_pose_arrived', arrival)
        values = dict(raised=raised, spread=spread, low=low)
        selected = {'high':'raised', 'low':'low', 'open':'spread'}[gesture]
        assert tracked and values[selected] > .85, (gesture, values)
        return dict(values, tracked=tracked)

    def hold(self, seconds, **keys):
        controls = self.module.BookInput(**keys)
        for _ in range(max(1, round(120 * seconds))):
            self.current = self.live_step(1/120, controls, True)
        return self.current

    def walk(self, x, **keys):
        sign = 1 if self.current['x'] < x else -1
        for _ in range(900):
            if sign * (x - self.current['x']) <= 0:
                return
            self.hold(1/120, move=sign, **keys)
        raise ValueError(('Cannot reach target', x, self.current))

    def turn(self, page):
        self.walk(6.75)
        assert self.current['turning'] and self.current['page'] == page
        label = 'turn_%d_to_%s' % (page+1, page+2 if page < 2 else 'end')
        for progress, suffix in ((.25, '_quarter'), (.50, ''), (.75, '_three_quarters')):
            self.hold(.4125)
            assert abs(self.current['turn'] - progress) < .021
            assert self.current['next_page'] == min(2, page+1)
            yield label + suffix
        for _ in range(55):
            self.hold(1/120)
            if not self.current['turning']:
                break
        assert not self.current['turning'] and self.current['camera_settle'] == 0.
        if page < 2:
            assert self.current['page'] == page+1 and self.current['mask'] == 0
            landing = 'p%d' % (page + 2)
            yield landing + '_landed'
            self.hold(.39)
            assert abs(self.current['camera_settle'] - .5) < .013
            yield landing + '_moving_in'
            self.hold(.41)
            assert self.current['camera_settle'] == 1.
            yield landing + '_settled'

    def route(self):
        high, low, spread = self.pose('high'), self.pose('low'), self.pose('open')
        self.hold(.03)
        assert self.current['page'] == 0 and self.current['mask'] == 0 and self.current['camera_settle'] == 1.
        yield 'p1_idle'
        self.walk(-3.95)
        self.hold(.38, attack=True)
        assert not self.current['mask'] and not self.current['pose_charge']
        self.hold(.4, **high)
        self.hold(.34, attack=True, **high)
        assert self.current['mask'] == 1
        self.hold(.08, **high)
        self.walk(1.85, **high)
        self.hold(.12, attack=True, **high)
        assert self.current['attack'] and self.current['goal_ready']
        yield 'p1_lit'
        yield from self.turn(0)
        self.walk(-.90, **spread)
        assert self.current['bridge'] > .99 and self.current['pose_active']
        yield 'p2_bridge'
        self.hold(.09, move=1, dash=True, **spread)
        assert self.current['dash'] and self.current['x'] > 0
        yield 'p2_dash'
        self.hold(.24, move=1, **spread)
        self.walk(2.0)
        assert self.current['mask'] == 1 and not self.current['goal_ready']
        for i,x in enumerate((2.15, 3.65, 5.15)):
            self.walk(x)
            assert self.current['lamp_near'] == i
            self.hold(.04, interact=True)
            assert self.current['last_lamp'] == i
            self.hold(.30)
            yield 'p2_lantern_%d' % (i+1)
        assert self.current['goal_ready'] and self.current['mask'] == 15
        self.hold(.60)
        yield 'p2_bookmark_lit'
        yield from self.turn(1)
        self.walk(-.85)
        for cue, expected, label in ((low, 1, 'p3_low'), (high, 3, 'p3_high')):
            self.hold(.25, **cue)
            self.hold(.41, throw=True, **cue)
            assert self.current['mask'] == expected and self.current['blade_phase'] == 1
            yield label
            self.hold(.20, **cue)
            assert self.current['blade_phase'] == 2
            self.hold(1.52)
        assert self.current['goal_ready'] and self.current['hits'] == 8
        yield from self.turn(2)
        assert self.current['finished'] and self.current['stage_clear'] and not self.current['camera_settle']
        yield 'ending'
        self.hold(.03, jump=True)
        assert self.current['page'] == 0 and self.current['mask'] == 0 and not self.current['finished']

    def publish(self):
        # TD may request a state cook multiple times in a single frame. Publish exactly
        # one sampled input result until its dependent CHOPs, geometry and TOPs cook.
        self.module._channels = self.current
        self.module._last_frame = absTime.frame
        self.chop.cook(force=True)
        for name in ('page','mask','turn','turning','finished','camera_settle','blade_phase','x','input_raise','input_spread'):
            assert math.isclose(float(self.chop[name][0]), self.current[name], abs_tol=1e-5), name
        for name in ('art_state', 'slash_state', 'dash_state'):
            node = self.g.op(name)
            if node is not None:
                node.cook(force=True)
        legacy = self.g.op('game_lifecycle').module
        if not legacy._blade_nodes:
            legacy._blade_nodes = [self.g.op('flyingBlade' + str(i)) for i in range(9)]
        legacy.draw_blade(self.module._game)

    def capture(self):
        self.publish()
        assert self.g.op('boss_rig') is None and self.g.op('book_guardian_actor') is None
        for name in ('book_actors', 'book_moon_actor', 'book_spread', 'book_folio', 'OUT_GAME'):
            node = self.g.op(name)
            assert node is not None, 'Missing render pass ' + name
            node.cook(force=True)
            assert not node.errors(), (node.path, node.errors())
        book = self.g.op('book_spread')
        # Match by uniform name so the check also works if the installer reorders vec blocks.
        bindings = {getattr(book.par, 'vec%dname' % i).eval(): i for i in range(book.seq.vec.numBlocks)}
        block = bindings['uBook']
        for axis, name in zip('xyzw', ('page','next_page','turn','book_time')):
            value = float(getattr(book.par, 'vec%dvalue%s' % (block,axis)).eval())
            assert math.isclose(value, self.current[name], abs_tol=1e-4), (self.label, name, value, self.current[name])
        settle = float(getattr(book.par, 'vec%dvaluez' % bindings['uCast']).eval())
        assert math.isclose(settle, self.current['camera_settle'], abs_tol=1e-4)
        image = self.output.numpyArray(delayed=False)
        assert image is not None and image.shape[:2] == (720, 1280), self.output.path
        rgb = image[::8, ::8, :3].astype(np.float32)
        assert np.isfinite(rgb).all() and float(rgb.std()) > .045, 'Empty rendered image'
        self.thumbnails[self.label] = rgb
        dest = self.directory / ('book_' + self.label + '.png')
        self.output.save(str(dest))
        data = dest.read_bytes()
        assert data.startswith(b'\x89PNG') and len(data) > 10000, dest
        wanted = ('page','mask','turn','next_page','finished','camera_settle','goal_ready','camera_tracking','pose_active',
                  'bridge','x','y','attack','dash','blade_phase','blade_x','blade_y')
        self.samples[self.label] = dict(file=dest.name, frame=absTime.frame, bytes=len(data),
            sha256=hashlib.sha256(data).hexdigest(), channels={k:self.current[k] for k in wanted})

    def visual_checks(self, differences, page_motion):
        for a, b in (('p1_idle','p2_bridge'), ('p2_bridge','p3_low'),
                     ('p1_lit','turn_1_to_2'), ('p3_high','ending'),
                     ('p2_landed','p2_moving_in'), ('p2_moving_in','p2_settled'),
                     ('p3_landed','p3_moving_in'), ('p3_moving_in','p3_settled')):
            delta = float(np.abs(self.thumbnails[a] - self.thumbnails[b]).mean())
            differences[a + '/' + b] = delta
            assert delta > .012, ('Indistinguishable displays', a, b, delta)
        # Compare the actual GPU image over the interior of the open book, excluding the HUD.
        # The page hinge is shader geometry; these image measurements confirm visible movement.
        for turn in ('turn_1_to_2', 'turn_2_to_3', 'turn_3_to_end'):
            for a, b in ((turn + '_quarter', turn), (turn, turn + '_three_quarters')):
                diff = np.abs(self.thumbnails[a][18:73,15:145] - self.thumbnails[b][18:73,15:145])
                mean = float(diff.mean())
                changed = float(np.mean(diff.max(axis=2) > .045))
                page_motion[a + '/' + b] = dict(mean=mean, fraction_changed=changed)
                assert mean > .003 and changed > .013, ('No visible page movement', a, b, mean, changed)

    def reset(self):
        self.module._game = self.module.StorybookGame()
        self.module._camera = self.module.CameraPose()
        self.current = self.live_step(0, self.module.BookInput())
        self.module._last_time = time.monotonic()
        self.publish()

    def start(self):
        error = None
        differences, page_motion = {}, {}
        reset_page = None
        try:
            self.reset()
            # Entire sequence runs inside one TD callback. No live frame elapses, no
            # input monkeypatching, no delayed callbacks, and no project saves.
            for self.label in self.checkpoints:
                self.capture()
            self.visual_checks(differences, page_motion)
        except BaseException:
            error = traceback.format_exc()
        try:
            self.reset()
            reset_page = int(self.chop['page'][0])
            assert reset_page == 0 and int(self.chop['mask'][0]) == 0
        except BaseException:
            error = (error or '') + '\nReset error:\n' + traceback.format_exc()
        self.report('failed' if error else 'passed', error=error, checkpoint=self.label,
                    reset_page=reset_page, pixel_differences=differences, page_motion=page_motion)


receipt_path = Path(project.folder) / '.runtime' / 'book_verify.json'
try:
    book_check = BookPlaybackCheck()
    book_check.start()
except BaseException:
    receipt_path.parent.mkdir(exist_ok=True)
    write_receipt(receipt_path, dict(status='failed', error=traceback.format_exc()))
print(receipt_path, json.loads(receipt_path.read_text(encoding='utf-8'))['status'])
