"""Progress across the old Night Watch, Dragon preview and combined campaign."""
import json
from pathlib import Path
from runpy import run_path

from tdmotion.fair import TravelSave
from tdmotion.island import Island


runtime = run_path(
    str(Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/orbit/unified.py'),
    init_globals=dict(DragonCampaign=object, TravelSave=TravelSave),
)


def test_old_stamp_excluded_and_existing_dragon_album_preferred(tmp_path):
    old = tmp_path / 'album.json'
    data = dict(version=1, clears=7, stamps=26, seals=7, night=True, sound=False)
    old.write_text(json.dumps(data), encoding='utf-8')
    island = Island()
    save = TravelSave(tmp_path / 'album-dragon.json', island)
    runtime['inherit_album'](save, island)
    assert save.snapshot(island) == dict(data, clears=3)
    assert json.loads(save.path.read_text()) == dict(data, clears=3)
    assert json.loads(old.read_text()) == data
    island.clears = 7
    island.stamps = 31
    save.sync(island)
    restored = Island()
    second = TravelSave(save.path, restored)
    runtime['inherit_album'](second, restored)
    assert second.snapshot(restored) == dict(data, stamps=31)


def test_fresh_island_does_not_invent_progress(tmp_path):
    island = Island()
    save = TravelSave(tmp_path / 'album-dragon.json', island)
    runtime['inherit_album'](save, island)
    assert island.clears == island.stamps == island.fair.seals == 0
    assert not save.path.exists()
