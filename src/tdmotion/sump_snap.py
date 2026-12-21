"""Visual finger snap for the Sump. Embedded in the campaign DAT as-is."""
import json
import math


class SnapDetector:
    """Open hand -> middle/thumb contact -> fast inward flick -> confirmation.

    The clock is MediaPipe packet arrival time, independent of TD render FPS.
    A snap is a one-frame edge. A fresh open hand is required after a loss,
    an index pinch or a snap. No microphone or classified gesture is needed.
    """

    MAX_GAP = .16
    MAX_FLICK = .145
    COOLDOWN = .60

    def __init__(self):
        self.reset()

    @property
    def ready(self):
        return self.state == 'ready'

    @property
    def pinched(self):
        return self.state == 'pinched'

    def reset(self):
        self.last_snap = self._stamp = None
        self._lost()

    def _clear(self, state='idle'):
        self.state = state
        self._contact = self._pressed = self._flick = None
        return False

    def _lost(self):
        self.visible = False
        self._side = self._palm = None
        self.middle_ratio = self.index_ratio = None
        return self._clear()

    def read(self, mp, now):
        """Read /project1/MediaPipe once per hand_results DAT update."""
        try:
            stamp = mp.fetch('hand_pose_arrived', None)
            if not 0. <= now-stamp < self.MAX_GAP:
                return self._lost()
            if stamp == self._stamp:
                return False
            if self._stamp is not None and stamp < self._stamp:
                return self._lost()
        except (AttributeError, TypeError, ValueError, OverflowError):
            return self._lost()
        try:
            packet = json.loads(mp.op('hand_results').text)
            result = packet.get('handResults', packet.get('gestureResults'))
            hands = result['landmarks']
            size = packet['resolution']
            if len(hands) != 1 or size['width'] <= 0 or size['height'] <= 0:
                return self.update(None, stamp)
            # A replacement hand can occupy the same part of the frame.
            labels = result.get('handednesses') or result.get('handedness')
            label = labels[0][0] if labels and labels[0] else {}
            side = label.get('categoryName') if label.get('score', 1.) >= .65 else None
            if side and self._side and side != self._side:
                self._lost()
            fired = self.update(hands[0], stamp, size['width']/size['height'])
            if self.visible and side:
                self._side = side
            return fired
        except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError):
            return self.update(None, stamp)

    def update(self, points, now, aspect=1.0):
        """Consume one 21-point MediaPipe hand, with normalized x/y and time in seconds."""
        try:
            if not math.isfinite(now) or not math.isfinite(aspect) or aspect <= 0.:
                return self._lost()
            if self._stamp is not None:
                if now < self._stamp:
                    return self._lost()
                if now == self._stamp:
                    return False
                if now-self._stamp > self.MAX_GAP:
                    self._lost()
            self._stamp = now
            if points is None or len(points) != 21:
                return self._lost()

            def point(i):
                x, y = points[i]['x'], points[i]['y']
                if not (0. <= x <= 1. and 0. <= y <= 1.):
                    raise ValueError('hand out of frame')
                return x*aspect, y

            wrist, thumb, index, root, middle = map(point, (0, 4, 8, 9, 12))
        except (IndexError, KeyError, TypeError, ValueError, OverflowError):
            return self._lost()

        size = math.dist(root, wrist)
        if not .04 <= size <= 1.:
            return self._lost()
        axis = ((root[0]-wrist[0])/size, (root[1]-wrist[1])/size)
        if self._palm is not None:
            prev, span, direction = self._palm
            if (not .65 < size/span < 1.55 or math.dist(prev, wrist) > .66*span
                    or math.dist(direction, axis) > .80):
                self._clear()
        self._palm = wrist, size, axis
        self.visible = True
        gap = self.middle_ratio = math.dist(middle, thumb)/size
        self.index_ratio = math.dist(index, thumb)/size
        # Project onto the wrist->middle-knuckle axis. A flick toward the palm
        # shortens this reach even with a sideways hand or mirrored video.
        reach = ((middle[0]-wrist[0])*axis[0]+(middle[1]-wrist[1])*axis[1])/size
        if self.last_snap is not None and now-self.last_snap < self.COOLDOWN:
            return self._clear('cooldown')
        if self.state == 'cooldown':
            self._clear()
        # Leave index-thumb pinches exclusively to CameraHand / SumpCampaign.
        if self.index_ratio < .43:
            return self._clear()
        if self.state == 'idle':
            if gap >= .64 and self.index_ratio >= .56 and reach >= 1.1:
                self.state = 'ready'
            return False

        if self._flick is not None:
            # A single bad landmark must not light anything.
            if (now-self._flick > self.MAX_GAP or gap < .42
                    or self._pressed[1]-reach < .17 or reach > 1.26):
                return self._clear()
            self.last_snap = now
            self._clear('cooldown')
            return True

        if gap <= .32:
            if self._contact is None:
                self._contact = now
            if now-self._contact >= .025:
                self.state = 'pinched'
            self._pressed = now, reach
            return False
        if not self.pinched:
            self._contact = self._pressed = None
            return False

        dt = now-self._pressed[0]
        if dt > self.MAX_FLICK:
            return self._clear()
        drop = self._pressed[1]-reach
        if gap >= .50 and reach <= 1.18 and drop >= max(.23, 2.0*dt):
            self._flick = now
        return False
