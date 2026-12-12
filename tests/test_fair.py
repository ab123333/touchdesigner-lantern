"""Controller and CameraHand replays of the festival and the island save."""
import json
import pytest
from tdmotion.fair import Fair, TravelSave
from tdmotion.island import Island, STOPS


def hand(i, closed, y=.6):
    x=(.26,.50,.76)[i]
    return (x,y,x,y,.23 if closed else .75)


def tick(w, n=1, sample=None, **keys):
    for j in range(n):
        edges={k for k in keys if k not in ('dx','dy')} if j==0 else set()
        assert w.update(keys,edges,1/60,sample) is None


def place(w, i):
    w.x,w.y=STOPS[i]
    tick(w)
    assert w.focus==i


def enter(w, i):
    place(w, i+8)
    tick(w,use=True)
    assert w.fair.mode==i
    tick(w)


def point(w, i):
    f=w.fair
    while f.lane!=i:
        tick(w,dx=1)
        tick(w)


def listen(w):
    for _ in range(300):
        tick(w)
        if w.fair.state==Fair.PLAY:
            return
    pytest.fail("Playback did not finish")


def test_walk_to_stall_and_hold_inputs_across_open():
    w=Island()
    tick(w,72,dx=1.)
    tick(w,80,dy=-1.)
    assert w.focus==9
    tick(w,12,use=True)
    assert w.fair.state==Fair.SHOW and not w.fair.count
    pos=w.x,w.y
    tick(w,100,dx=1)
    assert w.fair.lane==1 and (w.x,w.y)==pos
    tick(w,menu=True)
    assert not w.fair.mode


@pytest.mark.parametrize('camera',[False,True])
def test_replay_and_solve_bells(camera):
    w=Island()
    enter(w,Fair.BELLS)
    f=w.fair
    listen(w)
    tick(w,dx=1,use=True)
    assert f.state==Fair.MISS and not f.seals
    listen(w)
    for j in range(2):
        tick(w,dash=True)
        assert f.round==j
        listen(w)
        for i in f.melody:
            if camera:
                tick(w,3,hand(i,False))
                tick(w,10,hand(i,True))
            else:
                point(w,i)
                tick(w,use=True)
                tick(w)
    assert f.seals==1 and f.state==Fair.WON
    tick(w,170)
    assert not f.mode and w.prompt()==60
    enter(w,Fair.BELLS)
    assert f.melody!=(0,2,1)


def test_linked_windows_reset_and_stick_hysteresis():
    w=Island()
    enter(w,Fair.PETALS)
    f=w.fair
    for x in (.65,.47,.75,.26,.57):
        tick(w,3,dx=x)
    assert f.lane==1
    tick(w,use=True)
    assert f.turns==[2,3,4]
    tick(w,reset=True)
    assert f.turns==[1,2,3]
    for i in range(3):
        for _ in range(i+1):
            tick(w,2,hand(i,False))
            tick(w,6,hand(i,True))
    tick(w,30)
    assert f.seals==2 and f.state==Fair.WON


def test_loss_is_not_release_and_closed_reentry_is_not_press():
    w=Island()
    enter(w,Fair.LIGHTS)
    f=w.fair
    tick(w,sample=hand(0,False))
    tick(w,sample=hand(0,True))
    tick(w,3,hand(2,True,.41))
    assert f.lane==0 and abs(f.level[0]-f.HEIGHTS[0])<.05
    tick(w,2)
    tick(w,8,hand(0,True))
    assert not f.lit and not f.grip and not f.drag
    tick(w,70)  # let the cancelled lamp return before the next lift
    assert f.level[0]==.04
    tick(w,10,use=True)
    tick(w)
    assert f.mistake and not f.lit


@pytest.mark.parametrize('camera',[False,True])
def test_light_all_lanterns_and_change_time(camera):
    w=Island()
    f=w.fair
    f.seals=3
    enter(w,Fair.LIGHTS)
    for i,h in enumerate(f.HEIGHTS):
        if camera:
            tick(w,2,hand(i,False))
            tick(w,2,hand(i,True))
            tick(w,3,hand(i,True,.6-(h-.04)/3.3))
            tick(w,sample=hand(i,False,.6-(h-.04)/3.3))
        else:
            tick(w,round((h-.04)*60/.46),use=True)
            tick(w)
        assert f.lit & (1<<i)
    assert f.night and f.seals==7
    tick(w,160)
    assert f.dusk>.99 and w.prompt()==61
    tick(w,journal=True)
    tick(w,dash=True)
    assert not f.night and f.seals==7
    tick(w,menu=True)
    assert not f.mode


def test_camera_map_gesture_and_repeat_protection():
    w=Island()
    place(w,3)
    tick(w,29,hand(0,False))
    tick(w,5,hand(0,True))
    assert w.stamps==1
    place(w,4)
    tick(w,5,hand(0,True))
    assert not w.mode
    tick(w,sample=hand(1,False))
    tick(w,sample=hand(1,True))
    tick(w,92,hand(1,False))
    tick(w,3,hand(1,True))
    assert w.stamps==3
    place(w,5)
    tick(w,sample=hand(1,False))
    tick(w,120,hand(1,True))
    assert w.stamps==7 and w.focus==5
    place(w,10)
    tick(w,sample=hand(2,False))
    tick(w,sample=hand(2,True))
    assert w.fair.mode==Fair.PETALS
    assert w.fair.turns==[1,2,3]


def test_journal_tracks_one_destination_until_arrival():
    w=Island()
    tick(w,journal=True)
    tick(w,10,dy=1.)
    tick(w)
    tick(w,10,dx=1.)
    assert w.fair.destination==4
    tick(w,use=True)
    assert not w.fair.mode and w.fair.trail==4
    place(w,4)
    assert w.fair.trail==-1


def test_atomic_save_roundtrip_no_partial_puzzle_or_location(tmp_path):
    w=Island()
    path=tmp_path/'campaign'/'album.json'
    store=TravelSave(path,w)
    store.sync(w)
    assert not path.exists()
    w.stamps,w.clears,w.fair.seals=61,5,7
    w.fair.night,w.fair.sound=True,False
    enter(w,Fair.PETALS)
    store.sync(w)
    restored=Island()
    TravelSave(path,restored)
    assert TravelSave.snapshot(w)==TravelSave.snapshot(restored)
    assert restored.fair.dusk==1 and not restored.fair.mode and restored.focus==0
    assert not store.failed and list(path.parent.iterdir())==[path]


@pytest.mark.parametrize('bad',['{','null',json.dumps(dict(version=1,seals=7,clears=8,stamps=5)),
                               json.dumps(dict(version=1,seals=True,clears=4,stamps=3))])
def test_foreign_or_damaged_saves_dont_overwrite_on_launch(tmp_path,bad):
    path=tmp_path/'album.json'
    path.write_text(bad)
    w=Island()
    store=TravelSave(path,w)
    store.sync(w)
    assert not w.clears and not w.stamps and not w.fair.seals
    assert path.read_text()==bad


def test_temporarily_locked_save_retries_latest_snapshot(tmp_path,monkeypatch):
    import os
    from tdmotion import fair
    w=Island()
    store=TravelSave(tmp_path/'album.json',w)
    w.clears=1
    store.sync(w)
    replace=os.replace
    def denied(*args):
        raise PermissionError("busy")
    monkeypatch.setattr(fair.os,'replace',denied)
    w.fair.seals=2
    store.sync(w)
    assert store.failed and store.pending.is_file()
    assert json.loads(store.path.read_text())['seals']==0
    w.fair.seals=3
    store.sync(w)
    assert len(list(tmp_path.iterdir()))==2
    monkeypatch.setattr(fair.os,'replace',replace)
    store.retry_at=0.
    store.sync(w)
    assert not store.failed and store.pending is None
    assert json.loads(store.path.read_text())['seals']==3
    assert list(tmp_path.iterdir())==[store.path]
