"""Progress must reflect riding, walking, driving and ringing, in any order."""
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest


Homebell=run_path(str(Path(__file__).resolve().parents[1]/
                    'touchdesigner/storybook/sump/homebell.py'))['Homebell']


def drive(gate,**kwargs):
    return dict(dict(course=3,phase=2,time=3.7,received=321,lap=0,gate=gate,
                     gates=96,speed=53.3),**kwargs)


def test_does_not_overwrite_original_album_or_create_empty_progress(tmp_path):
    journey=Homebell(tmp_path,3)
    assert journey.mask==3 and journey.next_stop==2
    journey.collect(3,1.)
    assert not journey.path.exists()
    album=journey.path.with_name('album-dragon.json')
    album.parent.mkdir()
    album.write_text('unrelated save')
    journey.collect(7,2.,won=True)
    assert journey.mask==23 and journey.next_stop==3
    assert album.read_text()=='unrelated save'
    assert Homebell(tmp_path,7).mask==23


@pytest.mark.parametrize('bad',['{}','null','{"version":1,"bell":1,"wheel":"yes"}','[','{"version":2,"bell":true}'])
def test_invalid_additional_save_never_invents_a_finish(tmp_path,bad):
    dest=tmp_path/'.runtime/return-light.json'
    dest.parent.mkdir()
    dest.write_text(bad)
    assert Homebell(tmp_path,5).mask==5


def test_real_gate_deltas_not_countdown_pause_route_switch_or_a_stale_telemetry_sample(tmp_path):
    j=Homebell(tmp_path)
    for i,status in enumerate((drive(3,phase=1),drive(0,received=0),drive(0,time=0.),
                               drive(1,paused=True),drive(1,time=0.),drive(2,speed=0.),
                               drive(3,course=1),drive(0),drive(1),drive(1))):
        assert j.collect(0,i,race=status)==0
    assert not j.mask and j.gates==1
    j.collect(0,18.)
    assert j.gates==0
    assert not j.collect(0,20.,race=drive(1))
    assert not j.collect(0,21.,race=drive(2))
    assert j.collect(0,22.,race=drive(3))==8
    assert Homebell(tmp_path).mask==8


def test_dragon_wind_pays_for_one_gate_and_all_five_lights_persist(tmp_path):
    j=Homebell(tmp_path,7)
    j.collect(7,0.,race=drive(0,time=0.))
    assert not j.collect(7,1.,race=drive(0))
    assert j.collect(7,2.,race=drive(1))==8
    assert j.next_stop==4 and j.reward==3
    assert j.collect(7,3.,won=True)==16
    assert j.next_stop==j.reward==5
    assert Homebell(tmp_path,7).mask==31
    assert not j.collect(7,4.,won=True)


def test_failed_writes_are_retried_without_losing_current_progress(tmp_path):
    j=Homebell(tmp_path,1)
    bad=tmp_path/'.runtime'
    bad.write_text('occupied')
    j.collect(1,1.,won=True)
    assert j.dirty and j.mask==17
    bad.unlink()
    j.collect(1,4.)
    assert not j.dirty and Homebell(tmp_path,1).mask==17


def test_the_boat_waits_for_the_fifth_light_and_docks_once_on_the_island(tmp_path,monkeypatch):
    j=Homebell(tmp_path,7)
    uniform=Mock()
    monkeypatch.setitem(j.tick.__globals__,'uniform',uniform)
    monkeypatch.setitem(j.tick.__globals__,'MAP',3)
    island=NS(clears=7,focus=13,fair=NS(mode=0,hand=Mock()),reward=Mock())
    c=NS(race=NS(running=False),in_sump=False,current=3,progress=1.,island=island,
         level=NS(won=False),chime=Mock(),scene='map',display='book')
    j.tick(c,1.)
    j.collect(7,2.,race=drive(0))
    j.collect(7,3.,race=drive(1))
    j.tick(c,4.)
    assert j.mask==15 and not j.docked
    c.in_sump=c.level.won=True
    j.tick(c,7.)
    assert j.mask==31 and not j.docked
    island.reward.assert_not_called()
    c.in_sump=False
    j.tick(c,8.)
    assert j.docked and j.rearm==9. and island.overview
    island.fair.hand.assert_called_once_with(None)
    uniform.assert_any_call('map',6,31,5,0.,0.)
    j.tick(c,10.)
    uniform.assert_any_call('map',6,31,5,.5,0.)
    j.tick(c,12.)
    uniform.assert_any_call('map',6,31,5,1.,0.)
    j=Homebell(tmp_path,7)
    j.tick(c,20.)
    assert j.docked and j.sailing is None
    c.chime.assert_called_once_with('win')
    island.reward.assert_called_once_with(19)
