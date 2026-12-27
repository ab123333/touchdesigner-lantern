"""Near-geometry checks using the same planting code as the world packer."""
from pathlib import Path
import sys

import numpy as np
import pytest


@pytest.fixture(scope="module")
def planting():
    pytest.importorskip("cv2")
    paths = sys.path[:]
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "court"))
        import rootbed
        import heathers
        yield rootbed.RootBed, heathers.settle_turf
    finally:
        sys.path[:] = paths


def rect(x0, x1, z0, z1, y=.42):
    return np.array([[x, y, z] for x in (x0, x1) for z in (z0, z1)], dtype="<f4")


def test_slab_yaw_and_nonuniform_scale_match_world_axes(planting):
    RootBed, _ = planting
    bed = RootBed(origin=(-1., -12.), extent=16.)
    with pytest.raises(ValueError):
        bed.open(0., 0.)
    slab = rect(0., 2., -.5, .5)
    # Positive quarter turn takes the local +X end toward -Z.
    bed.reserve("ledge2", slab, [[5., 55., 0., np.pi/2, 1.5, 2., .5]])
    bed.seal(.2)
    assert not bed.open(5., -2.7)
    assert not bed.open(5., -3.18)
    assert bed.open(5., -3.4) and bed.open(5., 2.)
    assert bed.open(6., -1.) and bed.open(4., -1.)
    assert not bed.open(-2., 0.) and not bed.open(0., 5.)
    with pytest.raises(ValueError):
        bed.reserve("ledge2", slab, [])
    with pytest.raises(ValueError):
        bed.seal(.1)


def test_tree_reserves_collar_but_leaves_room_under_the_canopy(planting):
    RootBed, _ = planting
    bed = RootBed(origin=(0., 0.), extent=16.)
    tree = np.vstack([rect(-2., 2., -2., 2., -.1),
                      rect(-.45, .45, -.45, .45),
                      rect(-4., 4., -4., 4., 5.)])
    placement = [[8., 55., 8., 0., 1., 1., 1.]]
    bed.reserve("tree7", tree, placement)
    bed.reserve("carpet0", tree, placement)
    bed.seal(.299)
    assert not bed.open(8., 8.)
    assert bed.open(8., 9.1) and bed.open(11.2, 8.)


@pytest.mark.parametrize("obstacle", ["rock", "road", "cliff", "water", "slab"])
def test_roots_follow_their_mother_or_leave_the_whole_group_out(planting, obstacle):
    RootBed, settle = planting
    u, v = -16., -704.
    bed = RootBed(origin=(u, v), extent=16.)
    p = [[u + 4., 33., v + 5., 0., 1., 1., 1.]]
    bed.reserve("rock5", rect(-.32, .32, -.23, .23), p)
    bed.seal(.299)
    fields = dict(height=33., slope=.17, road=5., slab=1.)
    for key, value in (("road", .3), ("cliff", .85), ("water", 14.), ("slab", .15)):
        if key == obstacle:
            fields[{"cliff": "slope", "water": "height"}.get(key, key)] = value
    survey = {k: np.full((577, 577), value, "f") for k, value in fields.items()}
    x = u + np.array([4., 4.01, 3.2, 9., 9.14], "f")
    z = v + np.array([5., 5., 5., 7., 7.21], "f")
    x0, z0 = x.copy(), z.copy()
    parent = np.array([0, 0, 0, 3, 3])
    take = np.ones(len(x), bool)
    moved = settle(survey, bed, u, v, x, z, take, parent)
    if obstacle == "rock":
        assert moved == 3 and take.all()
        assert abs(x[0]-x0[0]) + abs(z[0]-z0[0]) > .5
    else:
        assert moved == 0 and not take[:3].any()
    assert take[parent[take]].all()
    assert take[3:].all()
    np.testing.assert_array_equal(x0[3:], x[3:])
    np.testing.assert_array_equal(z0[3:], z[3:])
    # Quantize and decode like World.clumps + FRootSeed.
    for coord, start in ((x, u), (z, v)):
        packed = np.rint((coord[take]-start)*4095.).astype("<u2")
        assert np.all(packed <= 16*4095)
        coord[take] = start + packed.astype("<f4") / 4095.
    assert bed.open(x[take].astype(float), z[take].astype(float)).all()


def test_packed_tree_forks_share_trunk_contour_and_grain(planting):
    """Inspect the real three LODs, including the two forks on the salt tree."""
    from specimens import specimens
    root = Path(__file__).resolve().parents[1]
    checked = [0, 0, 0]
    for name, _, meshes, _ in specimens(root / "Court"):
        if not name.startswith("tree"):
            continue
        for level, (vertices, _) in enumerate(meshes):
            # A stem circle spans two full bark repeats. The first circle of
            # each leader has to match a previous station on the parent stem.
            width = (38, 14, 7)[level]
            u = vertices[:, 9]
            first = np.flatnonzero((u[width-1:] == 2.) & (u[:1-width] == 0.))
            circles = first[:, None] + np.arange(width)
            rings = circles[np.isclose(u[circles], np.linspace(0., 2., width)).all(axis=1)]
            assert len(rings) >= 30, name
            previous = {}
            for i, ring in enumerate(rings):
                height = vertices[ring[0], 10]
                if i and (rings[i-1, -1]+1 != ring[0] or height <= vertices[rings[i-1, 0], 10]):
                    assert height in previous and height > 0., (name, level, height)
                    # Matching positions alone would still leave a lighting seam.
                    np.testing.assert_allclose(vertices[ring, :11], vertices[previous[height], :11], atol=2.e-6)
                    checked[level] += 1
                previous[height] = ring
    assert checked == [8, 8, 8]
