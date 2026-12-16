"""The painted head and body must never reintroduce the original prop art."""
from pathlib import Path
import runpy


KEEPER = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            'touchdesigner/storybook/lantern_room/keeper.py'))


def area(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def test_cut_sheet_tessellation_covers_each_concave_path_exactly():
    for name, _, path in KEEPER['SHEETS']:
        faces = list(KEEPER['triangulate'](path))
        assert len(faces) == len(path)-2, name
        weights = [area(path[i], path[j], path[k]) for i, j, k in faces]
        assert min(weights) > 0, name
        assert sum(weights) == abs(sum(area((0, 0), path[i-1], p)
                                       for i, p in enumerate(path))), name


def test_illustration_layers_and_registration():
    sheets = {key: z for key, z, _ in KEEPER['SHEETS']}
    assert list(sheets) == ['hem', 'mantle', 'mane', 'portrait', 'leftCord', 'rightCord', 'fringe']
    assert sheets['hem'] < sheets['mantle'] < sheets['mane'] < sheets['portrait']
    assert all(sheets[k] > sheets['mantle'] for k in ('leftCord', 'rightCord', 'fringe'))

    def layers(p):
        return {name for name, _, path in KEEPER['SHEETS']
                for i,j,k in KEEPER['triangulate'](path)
                if min(area(path[i],path[j],p), area(path[j],path[k],p), area(path[k],path[i],p)) >= 0}

    # Eyes and both horns stay together, while the hand, stove and window
    # in the source drawing must not appear anywhere on the keeper.
    for point in ((597,251),(634,246),(553,193),(625,193)):
        assert layers(point) == {'portrait'}
    assert 'mantle' in layers((635,400))
    assert 'fringe' in layers((424,390))
    for point in ((323,215),(391,209),(283,373),(167,476),(1440,264)):
        assert not layers(point)
