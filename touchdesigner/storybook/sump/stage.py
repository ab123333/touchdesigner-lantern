"""The controller owns the combat clock and streams the current pose to Cairn."""
import mmap
import struct
from pathlib import Path
import numpy as np


# Timed pulses use the controller's existing motor scheduler. Its stop
# report and priority handling also apply to photo mode and chapter exit.
COAST_RUMBLE={
    # Left motor for low impulses, right for the fine tension of a chain.
    'vow_wing': (3, ((16,53,26),(0,0,43),(17,71,35),(46,107,33))),
    'vow_sky':  (3, ((8,65,49),(0,0,32),(11,43,39),(0,0,16),(9,27,23))),
    'vow_kiln': (3, ((49,12,57),(0,0,28),(83,9,64),(42,13,45))),
    'vow_now':  (4, ((2,127,22),(0,0,39),(1,156,24))),
    'vow_echo': (5, ((116,179,39),(0,0,33),(24,122,45),(0,0,53),(6,66,63))),
    'vow_cut':  (2, ((6,94,21),(15,24,26))),
    'vow_rock': (2, ((82,15,42),(14,48,21))),
    'vow_hot':  (2, ((41,23,36),(73,34,37),(69,9,47))),
    'vow_wave': (2, ((44,0,34),(28,0,35))),
    'vow_burn': (4, ((152,87,37),(84,14,31),(0,0,35),(53,23,26))),
}
if 'PATTERNS' in globals():PATTERNS.update(COAST_RUMBLE)


class SumpRenderer:
    def __init__(self,g):
        import td
        self.runtime=g.op('sump_mesh').module
        self.host_class=g.op('ct5_host').module.RaceHost
        def top(name,x,y):
            op=g.op(name)
            if op is None:
                op=g.create(td.scriptTOP,name)
                op.nodeX,op.nodeY=x,y
            op.par.callbacks=g.op('palette_callbacks')
            return op
        self.rig=top('sump_rig',3370,2350)
        self.rig.par.format='rgba32float'
        self.render=top('court_image',3370,2170)
        self.render.store('palette',np.zeros((1,1,4),dtype='uint8'))
        self.render.cook(force=True)
        g.op('sump_scene').par.tops=self.render.path+' '+self.rig.path
        self.host=self.pose=self.previous=None
        self.error=''
        self.started=self.visible=.0
        self.seq=self.seen=0
        self.ready=False
        self.last_packet=None
        self.install=None
        self.opening=False
        self.load_issue=0

    def start(self):
        self.close()
        self.load_issue=0
        self.error=''
        self.started=time.monotonic()
        self.visible=.0
        self.seq=self.seen=0
        self.ready=False
        home=Path(project.folder)/'Court'
        if not (home/'Volumes').exists():
            self.launch(home)
            return
        # Cold checkouts need a one-time lossless unpack. Only file I/O is
        # allowed on the worker. UE, TOPs and the campaign stay on TD's thread.
        import threading
        self.opening=True
        if self.install is None:
            errors=[]
            # Publish a single immutable snapshot. The loader never touches
            # a TD operator, including when the player returns to the island.
            progress=[(0,0.,0.,0.)]
            def report(key,done,total):
                phase={'world':1,'textures':2,'checking':4}[key]
                progress[0]=(phase,done/total,done*1.e-6,total*1.e-6)
            def unpack():
                try:prepare_court(home,report=report)
                except Exception as exc:errors.append(exc)
            worker=threading.Thread(target=unpack,daemon=True,name='Coast volumes')
            self.install=(worker,errors,home,progress)
            worker.start()
        self.poll_install()

    def poll_install(self):
        if not getattr(self,'opening',False):return
        worker,errors,home,_=self.install
        if worker.is_alive():return
        self.install=None
        self.opening=False
        if errors:
            self.failure(errors[0],volumes=True)
            return
        self.launch(home)

    def launch(self,home):
        try:
            exe=home/'Windows/Cairn/Binaries/Win64/Cairn-Win64-Shipping.exe'
            site=home/'Kingdom.site'
            for file,min_size in ((exe,50000000),(site,10000000),
                                  (home/'Region.npz',100000),(home/'World.stands',10000),
                                  (home/'World.clumps',1000000)):
                if not file.is_file() or file.stat().st_size<min_size:
                    raise FileNotFoundError(str(file)+' missing or incomplete. Check Git LFS.')
            host=self.host=self.host_class()
            host.previous=self.previous
            # A busy HDD can still be mapping the 1 GB site at 100 seconds.
            # Only the first frame gets a longer timeout. A dead child still
            # exits immediately, and a stalled running game keeps its 15 s limit.
            host.startup_timeout=240
            self.pose=mmap.mmap(-1,16+640*48,tagname='CairnPose_'+host.tag)
            # A process-local limit lets a laptop keep all material and shadow detail.
            import os
            extra=['-NoSound','-d3d11','-CourtSite='+str(site)]
            limit=os.environ.get('LANTERN_COAST_FPS','').strip()
            if limit in ('24','30','40','45','50','60'):
                extra.append('-CairnFPS='+limit)
            if not host.start(exe,extra=extra):
                raise RuntimeError(host.fail)
        except Exception as exc:
            self.failure(exc)

    def failure(self,exc,volumes=False):
        import errno
        # Use concise local instructions on the card. Keep the full path and
        # OS detail in the TD textport for a developer diagnosing the failure.
        self.load_issue=0
        if getattr(exc,'errno',None)==errno.ENOSPC or getattr(exc,'winerror',None) in (39,112):
            self.load_issue=2
        elif isinstance(exc,PermissionError):
            self.load_issue=3
        elif isinstance(exc,FileExistsError) or (volumes and isinstance(exc,RuntimeError)):
            self.load_issue=4
        elif volumes or isinstance(exc,FileNotFoundError):
            self.load_issue=1
        elif not getattr(self,'ready',False) and str(exc)=='Timeout waiting for CT5 frame':
            self.load_issue=5
        self.error=str(exc) or 'Cairn exited'
        print('Ashen Court:',self.error)
        self.close()

    def close(self):
        self.opening=False
        self.ready=False
        if self.host is not None:
            if self.host.process is not None:self.previous=self.host.process
            self.host.close()
            self.host=None
        if self.pose is not None:
            self.pose.close()
            self.pose=None
        self.last_packet=None
        self.render.store('palette',np.zeros((1,1,4),dtype='uint8'))

    def submit(self,packet):
        # Mark a write with an odd counter. UE ignores partial matrix arrays.
        self.seq=(self.seq+2)&0xfffffffe or 2
        struct.pack_into('<I',self.pose,0,self.seq-1)
        self.pose[16:]=packet.tobytes()
        struct.pack_into('<I',self.pose,0,self.seq)

    def receive(self):
        h=self.host
        h.tick((True,0,False))
        if not h.active:raise RuntimeError(h.fail or 'Cairn window closed')
        # Two 60 Hz clocks can line up while UE is copying a frame. A short
        # lock budget avoids skipping a whole series of those frames. On a
        # timeout the host keeps the last complete image without recooking.
        img=h.image(wait_ms=3)
        if h.frame>self.seen and img is not None:
            self.seen=h.frame
            if h.frame>=7 and h.status.get('phase')==2:
                self.render.store('palette',img)
                self.render.cook(force=True)
                if not self.ready:self.visible=time.monotonic()
                self.ready=True

    def hold(self):
        self.poll_install()
        # F2 and the inactive game switch pause simulation without orphaning UE.
        if self.host is not None:
            try:self.receive()
            except Exception as exc:self.failure(exc)

    def draw(self,s):
        self.poll_install()
        data=self.runtime.court_palette(s)
        now=time.monotonic()
        if self.host is not None:
            try:
                self.submit(data)
                self.receive()
            except Exception as exc:self.failure(exc)
        data[534,0]=self.ready,bool(self.error),now-self.started,max(0.,now-self.visible) if self.ready else 0.
        if not self.ready:
            if self.error:data[534,1]=(-self.load_issue,0.,0.,0.)
            elif self.install is not None:data[534,1]=self.install[3][0]
            else:data[534,1]=(3.,1.,max(0.,now-getattr(self.host,'began',now)),0.)
        self.rig.store('palette',data)
        self.rig.cook(force=True)
        self.last_packet=data


class SumpCampaign(UnifiedCampaign):
    def __init__(self,game):
        super().__init__(game)
        self.journey=Homebell(project.folder,self.island.clears)
        self.site=SumpRenderer(game)
        self.mouse=SumpMouse(game)
        self.snap=SnapDetector()
        self.level=None
        self.enter_sump()
        self.last=time.monotonic()
        self.score=IslandMusic()
        self.music=game.op('sump_bgm')
        self.music_out=game.op('sump_bgm_out')
        self.music_mix=game.op('sump_bgm_mix')
        self.music_info=game.op('sump_bgm_info')
        self.music_time=self.last
        self.music_menu=MusicMenu(project.folder,self.music.par.volume.eval())
        self.music.par.volume=self.music_menu.volume
        game.op('music_switch').par.index=0
        self.music.par.reloadpulse.pulse()
        self.update_music()
        self.music.par.play=True
        self.music.par.cuepulse.pulse()
        self.music_out.par.active=True

    def update_music(self):
        now=time.monotonic()
        distance=None
        race=getattr(self,'race',None)
        if self.current==MAP and not self.in_sump and not (race and race.running):
            x,y=STOPS[13]
            distance=math.hypot(self.island.x-x,self.island.y-y)
        sample=self.music_info['true_sample']
        length=self.music_info['true_file_length']
        gain=self.score.advance(sample[0] if sample is not None else -1,
                                length[0] if length is not None else 0,
                                distance,now-self.music_time)
        self.music_time=now
        if abs(self.music_mix.par.gain.eval()-gain)>1e-7:
            self.music_mix.par.gain=gain

    def load_coast(self,resume=True):
        folder=Path(project.folder)
        try:
            result=self.site.runtime.Pilgrimage(folder/'Court/Region.npz',
                                    folder/'.runtime/rain_coast.json',resume=resume)
        except Exception as exc:
            # Keep the menu, retry key and error overlay available even
            # when only a .toe (or a Git LFS pointer) was copied.
            self.site.failure(exc)
            if self.level is None:
                self.level=self.site.runtime.AshenCourt()
            return False
        self.level=result
        return True

    def enter_sump(self):
        self.mouse.release()
        self.snap.reset()
        self.in_sump=True
        self.photo_clutch=False
        self.restart_held=0.
        ok=True
        if not getattr(self.level,'coast_live',False) or self.level.won:
            ok=self.load_coast()
        self.level.relics=self.journey.mask
        self.level.held={'use','accept','menu'}
        self.level.map_open=False
        self.level.mouse_active=False
        self.hand_armed=False
        self.held=set()
        if ok:self.site.start()
        self.site.draw(self.level)
        self.game.op('ct5_switch').par.index=3

    def save_coast(self):
        if getattr(self.level,'coast_live',False):
            self.level.write_progress()

    def stop_music(self):
        if self.in_sump:self.save_coast()
        self.music_out.par.active=False
        self.music.par.play=False
        self.music_menu.save()
        self.journey.save(time.monotonic(),True)

    def leave_sump(self):
        if self.level is not None:self.level.portrait=None
        self.save_coast()
        self.site.close()
        self.mouse.release()
        self.snap.reset()
        self.in_sump=False
        _feedback.stop()
        self.game.op('ct5_switch').par.index=0
        self.island.fair.hand(None)
        self.island.x,self.island.y=STOPS[13]
        self.island.focus=13
        self.island.notice=self.island.burst=self.island.speed=self.island.dashing=0.
        self.island.follow(1.)
        self.blocked=True
        self.held=set()
        self.animate(MAP,0.)
        self.draw_island()

    def frame(self):
        if self.in_sump and not self.game.par.Active:
            self.site.hold()
            self.mouse.release()
            self.snap.reset()
        try:
            super().frame()
        except Exception:
            self.mouse.release()
            raise

    def buttons(self):
        b=super().buttons()
        if not self.in_sump:return b
        keys=self.game.op('keyboard')
        pad=self.game.op('dualsense_raw')
        def key(k):
            v=keys['k'+k]
            return int(bool(self.game.par.Keyboard) and v is not None and v[0]>.5)
        def stick(k):
            v=pad[k]
            if not self.connected or v is None:return 0.
            return v[0] if abs(v[0])>.2 else 0.
        b['turn']=key('l')-key('j') or stick('zaxis')
        b['pitch']=key('k')-key('i') or stick('zrot')
        b['restart']=key('t')
        b['accept']=b['accept'] or key('space')
        def button(i):
            c=pad['b'+str(i)]
            return self.connected and c is not None and c[0]>.5
        # The campaign's R1 normally duplicates sprint. Here it attacks.
        b['dash']=False
        # L3 cycles only while locked. With the map out it turns the page.
        ride=button(11) and (self.level.locked<0 or self.level.map_open)
        b['ride']=key('x') or ride
        # Only the controller shares a button between rolling and sprinting.
        b['run_key']=button(3)
        b['attack']=key('u') or button(6)
        b['heavy']=key('y') or button(8)
        b['heal']=b['1'] or button(4)
        b['guard']=key('f') or button(5)
        # L1 + touchpad uses the same inspection key as the paper scenes.
        pad_click=button(14)
        b['photo_pad']=button(5) and pad_click and not self.level.map_open
        # Keep the touchpad consumed until it is up, even when L1 comes
        # off first or the player holds both buttons as the game resumes.
        self.photo_clutch=pad_click and (b['photo_pad'] or getattr(self,'photo_clutch',False))
        b['orbit']=bool(b.get('orbit') or key('o') or b['photo_pad'])
        b['journal']=bool(key('q') or (pad_click and not self.photo_clutch))
        if b['photo_pad']:b['guard']=False
        b['wide']=key('v')
        b['lock']=key('h') or button(12)
        b['cycle']=key('b') or (button(11) and not ride)
        b['dodge']=key('c') or button(7)
        # Guard + interact lets a pad-only player kindle or arrest the bells.
        spark=button(5) and button(1)
        b['torch']=key('g') or spark
        if spark:b['use']=b['guard']=False
        enabled=self.site.ready and bool(self.game.par.Keyboard) and not (self.level.map_open or
                 self.level.won or b['menu'] or (b['journal'] and getattr(self.level,'portrait',None) is None))
        was_captured=self.mouse.view is not None
        self.mouse.actions(b)
        b['look_x'],b['look_y']=self.mouse.sample(enabled)
        # Use held states for sprint, even before the first capture click.
        # Query keyboard modifiers only while this PLAY window has focus.
        if enabled and (self.mouse.view or (self.mouse.window and self.mouse.window.foreground())):
            b['dash']=b['dash'] or self.mouse.modifier(0x10) or bool(self.mouse.panel.panel.rselect.val)
            if self.mouse.view and b['attack'] and self.mouse.modifier(0x11):
                b['attack'],b['heavy']=False,True
        if was_captured and not self.mouse.view:
            b['attack']=b['heavy']=b['lock']=False
        return b

    def update(self,b,dt,hand=None):
        if not self.in_sump:
            if (self.current==MAP and self.island.fair.mode==0 and self.island.focus in (12,13)
                    and time.monotonic()<self.journey.rearm):
                hand=None
            return super().update(b,dt,hand)
        self.game.op('ct5_switch').par.index=3
        s=self.level
        if b.get('menu') or (s.won and b.get('use')):
            self.leave_sump()
            return
        if not self.site.ready:
            if self.site.error and b.get('restart') and 'restart' not in s.held:
                if getattr(s,'coast_live',False) or self.load_coast():
                    s=self.level
                    s.relics=self.journey.mask
                    self.site.start()
                self.restart_held=-1.
            s.held={k for k,v in b.items() if v}
            self.site.draw(s)
            self.mouse.release()
            self.snap.reset()
            return
        if getattr(s,'coast_live',False) and s.framing(b):
            # A held T can never be carried through the camera as a restart.
            self.restart_held=-1. if b.get('restart') else 0.
            s.restart_meter=.0
            self.snap.reset()
            self.hand_armed=False
            s.advance(dt,b)
            self.site.draw(s)
            return
        if not b.get('restart'):
            self.restart_held=0.
        elif self.restart_held>=0.:
            self.restart_held+=min(.1,dt)
            if self.restart_held>=1.6:
                self.snap.reset()
                self.restart_held=-1.
                if not self.load_coast(False):
                    self.site.draw(s)
                    return
                s=self.level
                s.relics=self.journey.mask
                s.held={k for k,v in b.items() if v}
                s.tip(61,'turn')
        s.restart_meter=max(0.,self.restart_held/1.6)
        if b.get('mute') and 'mute' not in s.held:
            self.island.fair.sound=not self.island.fair.sound
            self.save.sync(self.island)
        now=time.monotonic()
        enabled=bool(self.game.par.Active) and not (s.map_open or s.won or b.get('journal') or not s.alive)
        if enabled and self.mouse.window and not self.mouse.window.foreground():enabled=False
        if enabled:
            mp=op('/project1/MediaPipe')
            if hand is None:hand=self.hand.read(mp,now)
            if self.snap.read(mp,now):b=dict(b,snap=True)
        else:
            self.snap.reset()
        s.gesture={'ready':1,'pinched':2,'cooldown':3}.get(self.snap.state,0)
        if enabled and s.gesture<2 and hand is not None and len(hand)==5:
            if hand[4]>.55:self.hand_armed=True
            if hand[4]<.35 and self.hand_armed:
                self.hand_armed=False
                if s.prompt:b=dict(b,use=True)
        else:self.hand_armed=False
        won=s.won
        s.advance(dt,b)
        if s.won and not won:self.save_coast()
        if s.won or s.map_open:self.mouse.release()
        s.mouse_active=self.mouse.view is not None
        combat_audio=any(k in ('wings','eclipse','casting','listen','answer','rain','meteor','vent',
                                   'wave','sear','light','heavy','hit','kill','dodge','lock','hurt','talk')
                         for k,_ in s.combat_events)
        for sound in s.events:
            self.chime(sound)
            if not combat_audio:
                self.vibrate(dict(turn='lock',win='clear',miss='miss',tick='land',
                                  note0='lift',note1='grab',note2='bridge').get(sound))
        for event,_ in s.combat_events:
            self.vibrate(dict(light='slash',heavy='throw',hit='break_seal',kill='clear',
                              dodge='dash',hurt='hard_land',death='miss',lock='align',
                              empty='reject',ignite='bell',talk='grab',block='pin',
                              parry='bell',heal='lift',bottle='fit',counter='throw',
                              stagger='break_seal',hammer='hard_land',shock='miss',
                              steam='hard_land',crack='reject',ring='bell',
                              wings='vow_wing',eclipse='vow_sky',casting='vow_kiln',
                              listen='vow_now',answer='vow_echo',rain='vow_cut',
                              meteor='vow_rock',vent='vow_hot',wave='vow_wave',sear='vow_burn',
                              mount='dash',travel='bridge',gear='pin',discover='lock',
                              compass='align',rest='lift',**{'return':'land'}).get(event))
            if event=='break':self.vibrate('hard_land')
            sound=dict(death='miss',ignite='turn',empty='tick').get(event)
            if sound:self.chime(sound)
        self.site.draw(s)


_unified_exit=onExit
def onExit():
    try:
        if _campaign is not None and hasattr(_campaign,'mouse'):
            _campaign.site.close()
            _campaign.stop_music()
            _campaign.mouse.release()
    finally:
        _unified_exit()
