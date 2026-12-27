"""Checks for the art build independent of an Unreal or Grape installation."""
from pathlib import Path
from runpy import run_path
import hashlib
import json

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tools" / "court" / "data"


@pytest.fixture(scope="module")
def prepare():
    pytest.importorskip("cv2")
    return run_path(str(ROOT / "unreal" / "prepare.py"))


def test_every_coast_surface_has_pinned_2k_sources():
    records = json.loads((ROOT / "unreal/Maps/sources.json").read_text(encoding="utf8"))
    assert [x["id"] for x in records] == list(range(36))
    for item in records:
        assert item["resolution"] == "2k"
        assert item["license"] == "CC0 1.0"
        for name, digest in item["inputs"].items():
            assert Path(name).name == name
            assert len(bytes.fromhex(digest)) == 32
        if 12 <= item["id"] <= 16:
            textures = [k for k in item["inputs"] if k.endswith(".jpg")]
            assert len(textures) == 3 and all(k.endswith("_2k.jpg") for k in textures)
        else:
            assert {"Diffuse.jpg", "nor_gl.jpg", "Rough.jpg", "Displacement.jpg"} <= item["inputs"].keys()


def test_model_download_respects_the_requested_resolution(prepare, monkeypatch):
    urls = prepare["source_urls"]
    meta = {"gltf": {"2k": {"gltf": {"url": "mesh", "include": {
        "textures/sample_diff_2k.jpg": {"url": "surface"},
        "sample.bin": {"url": "vertices"}}}}}}
    monkeypatch.setitem(urls.__globals__, "fetch", lambda url: json.dumps(meta))
    assert urls("sample", True, resolution="2k") == {
        "sample.gltf": "mesh", "sample_diff_2k.jpg": "surface", "sample.bin": "vertices"}


def test_input_verification_rejects_stale_cache(prepare, tmp_path):
    path = tmp_path / "cloth"
    path.mkdir()
    (path / "Rough.jpg").write_bytes(b"old")
    record = {"name": "cloth", "id": 25, "resolution": "2k",
              "inputs": {"Rough.jpg": hashlib.sha256(b"current").hexdigest()}}
    with pytest.raises(ValueError, match="Original changed"):
        prepare["inputs"](record, tmp_path, False)


def test_irregular_weave_mips_and_linear_channels(prepare, tmp_path):
    # Small square target to exercise the same path as the irregular 2K scans.
    output = tmp_path / "maps"
    output.mkdir()
    files = {}
    for tag, colour in [("nor_gl", (239, 87, 96)), ("Diffuse", (48, 76, 215)),
                        ("Rough", 117), ("Displacement", 23), ("AO", 238)]:
        file = tmp_path / (tag + ".jpg")
        files[file.name] = file
        rows = 67 if tag == "Diffuse" else 66
        plane = np.full((rows, 64, 3), colour, np.uint8)
        prepare["write"](file, plane)
    prepare["pack"](25, files, output)
    result = [prepare["read"](output / ("T_25_" + name)) for name in ("A.jpg", "N.png", "R.png")]
    assert all(v.shape == (64, 64, 3) for v in result)
    assert np.allclose(result[1][0, 0], [239, 168, 96], atol=2)
    assert np.array_equal(result[2][0, 0], [23, 117, 238])


@pytest.mark.parametrize("name", ["ogive", "lancet", "spire_arch", "foiled", "flyer",
                                  "rake", "acanthus", "blown", "spout"])
def test_carved_members_are_closed_and_oriented(name):
    with np.load(DATA / "Vigil.npz", allow_pickle=False) as kit:
        points, faces = kit[name + "_p"], kit[name + "_f"]
        noise = kit[name + "_noise"]
    assert len(noise) == len(points) and np.isfinite(noise).all()
    assert np.isfinite(points).all() and np.ptp(points, axis=0).min() > .05
    assert faces.min() >= 0 and faces.max() < len(points)
    edges = np.vstack([faces[:, [k, (k + 1) % 3]] for k in range(3)])
    assert len(np.unique(edges, axis=0)) == len(edges)
    _, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    assert np.all(counts == 2)
    a, b, c = points[faces].astype("d").transpose(1, 0, 2)
    assert np.linalg.norm(np.cross(b - a, c - a), axis=1).min() > 1.e-10
    assert (a * np.cross(b, c)).sum() > .0
    if name in ("ogive", "lancet", "spire_arch"):
        # The opening goes through the wall, including the back and soffit.
        assert np.min(np.linalg.norm(points[:, :2], axis=1)) > .97
    if name == "foiled":
        assert np.min(np.linalg.norm(points[:, :2], axis=1)) > .53


def test_release_heath_is_rooted_on_visible_triangles():
    """Check the actual game buffers, including the split in every .4 m quad."""
    import struct

    # Collect only the upland terrain and the grass attached to it. Other
    # materials share the same file, including the streaming meadow's terrain.
    tiles = []
    blades = []
    glazing = set()
    with (ROOT / "Court/Kingdom.site").open("rb") as world:
        magic, version, batches, _ = struct.unpack("<4I", world.read(16))
        assert (magic, version) == (0x43414952, 4)
        for _ in range(batches):
            zone, _, material, n, count = struct.unpack("<5i", world.read(20))
            if material == 122:
                glazing.add(zone)
            if zone != 1 or material not in (17, 100):
                world.seek(72*n + 4*count, 1)
                continue
            v = np.fromfile(world, "<f4", 18*n).reshape(n, 18)
            if material == 17:
                tri = np.fromfile(world, "<u4", count).reshape(-1, 3)
                tiles.append((v, tri))
            else:
                world.seek(count*4, 1)
                blades.append(v.reshape(-1, 5, 18))
    assert tiles and blades and 1 in glazing

    # Use the rendered vertex colours and normals, not the source model's
    # floating-point approximations. Index with the centroid of the actual
    # triangle. A point near the diagonal may be on either triangle after
    # float32 quantisation, but its interpolated attributes must still match.
    origin = np.array([-200, -60])
    bank = np.full((631, 401, 7), np.nan, np.float32)
    support = np.zeros((630, 400, 2), bool)
    for v, tri in tiles:
        ij = np.rint(v[:, [0, 2]] / .4).astype(int) - origin
        i, j = ij.T
        assert (i >= 0).all() and (j >= 0).all()
        bank[j, i, 0] = v[:, 1]
        bank[j, i, 1:4] = v[:, 3:6]
        bank[j, i, 4:] = v.view(np.uint8)[:, 68:71] / 255.
        centre = ij[tri].sum(axis=1)
        i, j = (centre // 3).T
        second = (centre % 3).sum(axis=1) == 4
        support[j, i, second.astype(int)] = True

    total = 0
    for v in blades:
        total += len(v)
        assert np.array_equal(v[:, :, 13], np.broadcast_to(np.float32([0, 0, .58, .58, 1]), v.shape[:2]))
        assert (v[:, :, 9:13] == v[:, :1, 9:13]).all()
        assert (v[:, :, 14:17] == v[:, :1, 14:17]).all()
        p = v[:, :2, :3].astype(float).mean(1)
        np.testing.assert_allclose(v[:, 0, 9:11], p[:, [0, 2]] / 5.72, atol=6e-6)
        xz = p[:, [0, 2]] / .4 - origin
        ij = np.floor(xz).astype(int)
        x, z = (xz - ij).T
        i, j = ij.T
        second = (x + z > 1).astype(int)
        edge = np.minimum.reduce((x, 1.-x, z, 1.-z, abs(1.-x-z))) < .00005
        assert (support[j, i, second] | edge).all()
        a = bank[j + second, i + second]
        b = bank[j, i+1]
        c = bank[j+1, i]
        weight = np.abs(1.-x-z)
        expected = a * weight[:, None] + b * np.where(second, 1.-z, x)[:, None]
        expected += c * np.where(second, 1.-x, z)[:, None]
        valid = support[j, i, second]
        expected, p, v = expected[valid], p[valid], v[valid]
        np.testing.assert_allclose(p[:, 1]+.021, expected[:, 0], atol=.00005)
        normal = expected[:, 1:4]
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        assert np.min(normal[:, 1]) > .803
        np.testing.assert_allclose(v[:, 0, 11:13], normal[:, [2, 0]], atol=.00005)
        np.testing.assert_allclose(v[:, 0, 14:17], expected[:, 4:], atol=.00005)
    assert total > 150_000


def test_meadow_roots_can_read_their_rendered_road_and_slope():
    """The seed stream, rendered prairie and blade shader need one common grid."""
    import struct

    grid = np.full((577, 577, 6), np.nan, np.float32)
    with (ROOT / "Court/Kingdom.site").open("rb") as world:
        _, _, batches, _ = struct.unpack("<4I", world.read(16))
        for _ in range(batches):
            _, _, material, n, count = struct.unpack("<5i", world.read(20))
            if material != 102:
                world.seek(72*n + 4*count, 1)
                continue
            v = np.fromfile(world, "<f4", n*18).reshape(n, 18)
            world.seek(4*count, 1)
            i, j = np.rint((v[:, [0, 2]] + [576, 896]) * .5).astype(int).T
            xy = v[:, [1, 3, 4, 5, 11, 12]]
            existing = np.isfinite(grid[j, i, 0])
            np.testing.assert_array_equal(grid[j, i][existing], xy[existing])
            grid[j, i] = xy
    with (ROOT / "Court/World.clumps").open("rb") as f:
        assert struct.unpack("<4I", f.read(16)) == (0x54465554, 1, 72, 16)
        heights = np.fromfile(f, "<f4", 577*577).reshape(577, 577)
        present = np.isfinite(grid[:, :, 0])
        np.testing.assert_allclose(heights[present], grid[:, :, 0][present], atol=1e-5)
        # All four corners must be available for the shader, including
        # neighbours within a blade's maximum 23.5 cm scatter radius.
        eligible = np.isfinite(grid).all(axis=2) & (grid[:, :, 2] > 0.)
        valid = eligible[1:, 1:] & eligible[:-1, :-1] & eligible[1:, :-1] & eligible[:-1, 1:]
        total = 0
        for j in range(72):
            for i in range(72):
                n, = struct.unpack("<I", f.read(4))
                if not n:
                    continue
                assert n <= 8192
                seeds = np.fromfile(f, "<u2", n*4).reshape(n, 4)
                base = seeds[:, :2] / 8190. + [8*i, 8*j]
                for offset in (-.118, .118):
                    x, z = np.floor(base+offset).astype(int).T
                    assert (x >= 0).all() and (z >= 0).all()
                    assert (x < 576).all() and (z < 576).all() and valid[z, x].all()
                total += n
        assert not f.read(1)
    assert total > 4_000_000
