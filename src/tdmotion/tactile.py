"""Translate accepted simulation changes into DualSense cues. No button-down predictions."""
class TouchEvents:
    def __init__(self):
        self.previous = None

    def sample(self, scene, hero):
        # Keep a snapshot across frames. A CHOP may cook before the Execute DAT.
        stage = getattr(hero, 'lesson', getattr(hero, 'phase', 0))
        if scene==3:
            stage = 0
        puzzle = getattr(hero,'planks',None)
        signal = hero.fair.signal if scene == 3 else None
        event = puzzle.event if puzzle else None
        now = dict(scene=scene, hero=hero, stage=stage, event=event, signal=signal,
                   t=hero.time if scene==0 else hero.clock,
                   grounded=bool(hero.support) if scene==1 else getattr(hero,'grounded',True),
                   vy=getattr(hero,'vy',0), dash=getattr(hero,'dash_time',getattr(hero,'dashing',0)),
                   attack=getattr(hero,'attack_serial',0), cast=getattr(hero,'cast_serial',0),
                   piece=getattr(getattr(hero,'_pieces',None),'held',-1),
                   latch=getattr(hero,'latch',0), cart=getattr(hero,'cart',0),
                   hidden=getattr(hero,'hidden',False), boss=getattr(hero,'boss',0),
                   danger=getattr(hero,'detection',0), notice=getattr(hero,'notice',0),
                   grab=getattr(hero,'grab',0), ready=getattr(hero,'ready',False),
                   stamps=getattr(hero,'stamps',0), focus=getattr(hero,'focus',-1),
                   note=getattr(hero,'note',0), gauge=getattr(hero,'gauge',0),
                   mode=getattr(hero,'mode',0), drawer=getattr(hero,'drawer',0))
        prev = self.previous
        self.previous = now
        if (prev is None or prev['scene'] != scene or prev['hero'] is not hero
                or now['t'] < prev['t'] or stage < prev['stage']):
            return None
        # Pulse fields last until the next simulation sample. Re-reading the
        # same CHOP frame must not start a second cue.
        if event and event != prev['event']:
            return event
        if scene==3:
            new = now['stamps'] & ~prev['stamps']
            if new:
                return {1:'mill',2:'catch',4:'bloom'}.get(new,'win')
            # Consecutive trips may each set the reward timeout to exactly 2.1.
            if now['note']==20 and now['notice']>0 and now['focus']!=prev['focus']:
                return 'warp'
            if now['notice']>prev['notice'] and now['note'] in (9,10):
                return 'miss'
            if now['focus']==4 and now['mode']:
                if not prev['mode']:
                    return 'cast'
                if prev['gauge']<1<=now['gauge']:
                    return 'bite'
            if signal and signal!='tick' and (now['t']!=prev['t'] or signal!=prev['signal']):
                return signal
        elif scene==0:
            if stage>prev['stage'] and stage in (3,5):
                return 'break_seal' if stage==3 else 'bell'
            if now['attack']>prev['attack']:
                return 'slash'
            if now['cast']>prev['cast']:
                return 'throw'
            if now['piece']>=0 and now['piece']!=prev['piece']:
                return 'grab'
        elif scene==1:
            if stage>prev['stage']:
                cue = {1:'pin',3:'bell',4:'lift',5:'wedge',6:'lock',7:'grab',8:'lock'}.get(stage)
                if cue:
                    return cue
                # Drawer extension can finish on the same frame as takeoff.
            if prev['drawer']<.34<=now['drawer']:
                return 'drawer'
            if stage in (5,6) and now['ready'] and not prev['ready']:
                return 'align'
            if stage==7 and int(now['grab']*3)>int(prev['grab']*3):
                return 'pull'
        elif scene==2:
            if now['notice']>.4 and prev['notice']<now['notice']:
                return 'caught'
            if now['latch']>prev['latch']:
                return 'lock' if now['latch'] in (1,3) else 'pull'
            if stage>prev['stage'] and stage in (2,3):
                return 'bell' if stage==2 else 'rope'
            if now['boss']==2 and prev['boss']!=2:
                return 'sleeve'
            if int(now['danger']*3)>int(prev['danger']*3):
                return 'danger'
            if now['hidden'] and not prev['hidden']:
                return 'hide'
            # One detent per quarter turn of the wheel (radius 20).
            if int((now['cart']-223)/31.416)>int((prev['cart']-223)/31.416):
                return 'roll'
        if now['dash']>prev['dash']:
            return 'dash'
        vy = now['vy'] if scene==0 else -now['vy']/55.
        old_vy = prev['vy'] if scene==0 else -prev['vy']/55.
        if vy>1.6 and (prev['grounded'] or vy-old_vy>1.2):
            return 'jump'
        if now['grounded'] and not prev['grounded'] and old_vy<-.8:
            return 'hard_land' if old_vy < -7.25 else 'land'
        return None
