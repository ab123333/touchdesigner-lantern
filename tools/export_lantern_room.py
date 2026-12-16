"""Export the articulated lantern-room set as binary glTF 2.0 using only NumPy.

    python tools/export_lantern_room.py [Lantern-Room.glb] [--hybrid]

Run from any folder. The stage uses pixels, Y down. The GLB uses metres, Y up,
with the middle of the playable floor at (0, 0, 0) and the audience at +Z.
"""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import struct
import sys
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "assets" / "storybook" / "lantern_materials.png"
sys.path.insert(0, str(ROOT))
from touchdesigner.storybook.lantern_room.model import GROUPS, PAPER_GROUPS
from touchdesigner.storybook.lantern_room.sop import assemble_room
from touchdesigner.storybook.lantern_room.motion import room_pose


FPS = 30
DURATION = 12.
RESET = 10.5
ORIGIN = np.array([640., 640., 0.])
UP = np.diag([1., -1., 1.])
METRES = .01

# Rotational origins in the rig's bind pose. Pure sliding parts use their
# centres. Independent world-space nodes keep the same handles in a DCC.
PIVOTS = {
    "room": ORIGIN, "fire": (117, 606, -230),
    "body": (402, 631, -251), "head": (440, 273, -230),
    "beard": (450, 256, -190), "eyes": (474, 224, -197),
    "armL": (285, 334, -234), "foreL": (185, 342, -155),
    "fist": (206, 190, -65), "lantern": (301, 192, -28),
    "armR": (537, 345, -235), "foreR": (512, 557, -177),
    "palm": (594, 555, -60), "tray": (705.5, 478, 0),
    "drawer0": (112, 601.5, 0), "drawer1": (211.5, 533, 0), "drawer2": (345, 482.5, 0),
    "pin": (185, 600, 91), "bell": (685, 477, -35),
    "plank0": (483.5, 488, 0), "plank1": (574.5, 488, 0),
    "drum": (990, 391, -50), "wedge": (839, 416, 0),
    "boltLow": (1042, 319, -149), "boltHigh": (1165, 190, -149),
    "doorL": (1191.5, 381, -86), "doorR": (1236.5, 381, -86),
}


def demo(t):
    """Key the existing room pose inputs in the order of the attic puzzle."""
    def ease(start, end):
        u = max(0., min(1., (t-start)/(end-start)))
        return u*u*(3.-2.*u)

    phase = bisect_right((.45, 1.2, 2.5, 3.4, 4.35, 5.8, 7.55, 8.4), t)
    drawer = ease(.45, 1.2)
    tray = 478. - 51.*ease(3.4, 4.1)
    mask = (0, 1, 3)[bisect_right((1.65, 2.12), t)]
    return SimpleNamespace(
        clock=t, phase=phase, drawer=drawer, tray=tray,
        lamp_x=302.+63.*ease(4.35, 4.86),
        lamp_y=300.-90.*ease(4.35, 5.25)+214.*ease(5.8, 7.45),
        grab=ease(7.55, 8.4), planks=SimpleNamespace(mask=mask),
        x=float(np.interp(t, [0, .45, 1.2, 1.6, 2.5, 3.9, 4.35, 5.27, 7.4, 8.5, 9.9],
                            [76, 184, 184, 430, 685, 685, 835, 862, 939, 939, 1214])),
        y=tray+162.*(1.-ease(1.2, 1.65)), face=1.,
        ready=phase in (0, 2, 4, 5, 6),
        hold=.88*(drawer if phase < 3 else ease(2.5, 3.4)), fold=0.,
    )


def samples(hybrid=False):
    """Replay the rig through the return as well, keeping the elbows attached."""
    poses = []
    for frame in range(round(DURATION*FPS)+1):
        t = frame/FPS
        game = demo(min(t, RESET))
        if t > RESET:
            u = (t-RESET)/(DURATION-RESET)
            w = u*u*(3.-2.*u)
            game.tray = 427.+51.*w
            # Raise the tassel clear of the drawer before withdrawing the arm.
            retract = max(0., 3.*u-2.)
            game.lamp_y = 424.-124.*w
            game.lamp_x = 365.-63.*retract*retract*(3.-2.*retract)
            game.drawer = game.grab = 1.-w
        poses.append(room_pose(game,scenery=not hybrid))
    return np.array(poses, dtype=float)


def quaternions(m):
    """XYZW rotations, with continuous signs even across half turns."""
    a, b, c = m[:, 0].T
    d, e, f = m[:, 1].T
    g, h, i = m[:, 2].T
    # For a rotation matrix this symmetric matrix is 4*q*q.T - identity.
    k = np.array([[a-e-i, b+d, c+g, h-f], [b+d, e-a-i, f+h, c-g],
                  [c+g, f+h, i-a-e, d-b], [h-f, c-g, d-b, a+e+i]])
    q = np.linalg.eigh(k.transpose(2, 0, 1))[1][:, :, -1]
    dots = (q[1:]*q[:-1]).sum(axis=1)
    q[1:] *= np.cumprod(np.where(dots < 0., -1., 1.))[:, None]
    return q


def motion(matrices, pivot):
    """Convert world-space rig samples to glTF local pivot and TRS tracks."""
    linear, offset = matrices[:, :, :3], matrices[:, :, 3]
    visible = np.any(linear != 0., axis=(1, 2))
    # A missing plank has a zero matrix. Keep its pivot in place at zero
    # scale so it never interpolates across the set from the world origin.
    active = np.flatnonzero(visible)
    if len(active):
        nearest = np.abs(np.arange(len(visible))[:, None] - active).argmin(axis=1)
        linear, offset = linear[active[nearest]], offset[active[nearest]]
    else:
        linear = np.broadcast_to(np.eye(3), linear.shape)
        offset = np.zeros_like(offset)

    tr = (linear @ pivot + offset - ORIGIN) @ UP * METRES
    frame = UP @ linear @ UP
    scale = np.linalg.norm(frame, axis=1)
    scale[np.linalg.det(frame) < 0., 2] *= -1.
    rotation = frame / scale[:, None, :]
    if not np.allclose(rotation.transpose(0, 2, 1) @ rotation, np.eye(3), atol=1.e-4):
        raise ValueError("Room animation contains shear that cannot be stored as TRS")
    scale[~visible] = 0.
    return dict(translation=tr, rotation=quaternions(rotation), scale=scale)


def loop_track(path, values):
    """Close clock-driven and switched channels. Keep the rig's own return
    wherever it already lands at the first pose, including all four arm bones.
    """
    if np.allclose(values[-1], values[0], rtol=0., atol=1.e-6):
        return values.astype("<f4")
    values = values[:round(RESET*FPS)+1]
    u = np.linspace(0., 1., int(round((DURATION-RESET)*FPS))+1)[1:, None]
    w = u*u*(3.-2.*u)
    first, last = values[0], values[-1]
    if path == "rotation" and first @ last < 0.:
        first = -first
    tail = (1.-w)*last + w*first
    if path == "rotation":
        tail /= np.linalg.norm(tail, axis=1, keepdims=True)
    return np.concatenate((values, tail)).astype("<f4")


def linear_rgb(rgb):
    """glTF vertex colors and emissive factors use linear light."""
    return np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4)


WOOD, STRAW, PIGMENT, PAPER = range(4)
# Mean linear RGB measured inside the four tiles of lantern_materials.png.
# Divide out the paint's average tint before applying glTF's multiplicative
# COLOR_0. Otherwise ink and pigment get darkened twice under ordinary light.
GROUND_RGB = np.array([[.287, .029, .011], [.568, .208, .031],
                       [.283, .126, .150], [.866, .588, .332]])


def swatch(group, rgb, center, glow, vertices):
    """Assign a whole painted part to one tile. Never split a facet by color."""
    r, g, b = rgb
    if glow or group in ("screen", "doorLight", "eyes") or g > r:
        return PAPER
    if group == "body":
        return STRAW if g > 1.1*b and g > .44*r else PIGMENT
    if group == "room" and -35. < center[1] < 205. and center[2] > -180.:
        if r > .71:
            return PAPER
        return STRAW if g > b else PIGMENT
    # Bright metal, horns, ring studs and silk highlights use a pale ground.
    if r > .73 and g > .36:
        return PAPER
    # Sanctum timber is built from plain or bevelled blocks. Its turned
    # ceramics, cast kettle and upholstered pieces take painted finishes.
    if group == "room" and len(vertices) not in (8, 24):
        return PAPER if r > .55 else PIGMENT
    if group in ("head", "beard", "armL", "armR", "foreL", "foreR", "palm", "fist"):
        return PIGMENT
    if group == "lantern":
        return WOOD if g > b else PIGMENT
    return WOOD


def chart_parts(m):
    """Bind coordinates are per solid, so wood grain stays on moving parts."""
    chart, sizes, tiles = [], [], []
    for group, vertices, _, ink in m.parts:
        lo, hi = vertices.min(axis=0), vertices.max(axis=0)
        span, center = hi-lo, (hi+lo)*.5
        tile = swatch(group, ink[:3], center, ink[3], vertices)
        # Keep a common grain size on small details while fitting each large
        # plank inside one tile. Offset cuts so adjacent boards look different.
        size = np.maximum(span, (270., 178., 158., 135.)[tile])
        shift = (1.-span/size) * (.5+.46*np.sin(center*np.array([.071, .111, .139])))
        chart.append((vertices-lo)/size + shift)
        sizes.append(np.broadcast_to(span, vertices.shape))
        tiles.append(np.full(len(vertices), tile, dtype=np.int32))
    return np.vstack(chart), np.vstack(sizes), np.concatenate(tiles)


def texture_uv(points, xyz, span, tile, lamp=False):
    """Split UVs at hard edges. Use the long axis of each board as its grain."""
    normal = np.cross(points[:, 1]-points[:, 0], points[:, 2]-points[:, 0])
    major = np.abs(normal).argmax(axis=1)
    axes = np.array([[2, 1], [0, 2], [0, 1]])[major]
    width, height = np.take_along_axis(span, axes, axis=1).T
    swap = (tile == WOOD) & (height > width)
    axes[swap] = axes[swap, ::-1]
    uv = np.take_along_axis(xyz, axes[:, None, :], axis=2)
    if lamp:
        # Unwrap the paper cylinder. Its only vertical seam faces backstage.
        walls = major != 1
        x, y, z = points[walls].transpose(2, 0, 1)
        u = .5 + np.arctan2(x-302., z+28.) / (2.*np.pi)
        u[(np.ptp(u, axis=1)[:, None] > .5) & (u > .5)] -= 1.
        uv[walls, :, 0] = u
        uv[walls, :, 1] = (y-244.)/113.
    # Inset to prevent bilinear and mip filtering across quadrant edges.
    corner = np.column_stack((tile % 2, tile // 2))
    return .5*(corner[:, None, :] + .032 + .936*np.clip(uv, 0., 1.))


class Glb:
    def __init__(self):
        self.data = bytearray()
        self.clip = dict(name="Lantern Room | 12 s loop", channels=[], samplers=[],
                         extras=dict(loop=True, fps=FPS))
        self.doc = dict(asset=dict(version="2.0", generator="Lantern Room"),
                        scene=0, scenes=[dict(name="Lantern Room", nodes=[])],
                        meshes=[], materials=[], nodes=[], accessors=[], bufferViews=[],
                        animations=[self.clip])
        times = np.arange(int(DURATION*FPS)+1)/FPS
        self.times = self.accessor(times, bounds=True)
        self.embed_texture(ATLAS.read_bytes())

    def embed_texture(self, png):
        if not png.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Expected a PNG atlas at {ATLAS}")
        width, height = struct.unpack_from(">II", png, 16)
        if width != height:
            raise ValueError("The four material tiles require a square atlas")
        view = dict(buffer=0, byteOffset=len(self.data), byteLength=len(png))
        self.doc["images"] = [dict(name="Lantern materials", mimeType="image/png",
                                   bufferView=len(self.doc["bufferViews"]))]
        self.doc["bufferViews"].append(view)
        self.data.extend(png)
        self.data.extend(b"\0" * (-len(self.data) % 4))
        self.doc["samplers"] = [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]
        self.doc["textures"] = [dict(source=0, sampler=0)]

    def accessor(self, values, vertex=False, bounds=False, color=False):
        # Each bufferView holds one tightly packed attribute or animation track.
        a = np.asarray(values).reshape(len(values), -1)
        if not len(a) or not np.isfinite(a).all():
            raise ValueError("Empty or invalid glTF attribute")
        kind = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}[a.shape[1]]
        if color:
            a = np.rint(np.clip(a, 0., 1.)*65535.).astype("<u2")
        else:
            a = a.astype("<f4")
        view = dict(buffer=0, byteOffset=len(self.data), byteLength=a.nbytes)
        if vertex:
            view["target"] = 34962  # ARRAY_BUFFER
        acc = dict(bufferView=len(self.doc["bufferViews"]), count=len(a), type=kind,
                   componentType=5123 if color else 5126)
        if color:
            acc["normalized"] = True
        if bounds:
            acc.update(min=a.min(axis=0).tolist(), max=a.max(axis=0).tolist())
        self.doc["bufferViews"].append(view)
        self.doc["accessors"].append(acc)
        self.data.extend(a.tobytes())
        self.data.extend(b"\0" * (-len(self.data) % 4))
        return len(self.doc["accessors"])-1

    def materials(self, ink, tiles):
        # Emission is not vertex alpha in glTF. Keep glowing pigments separate
        # and use a different surface roughness for each painted ground.
        index = tiles.copy()
        grounds = (("Lacquered timber", .58), ("Rice straw", .94),
                   ("Mineral pigment", .82), ("Washi", .91))
        glowing = ink[:, 3] > 0.
        palette, remap = np.unique(ink[glowing], axis=0, return_inverse=True)
        index[glowing] = remap+len(grounds)
        for j, rgb_e in enumerate(np.vstack((np.zeros((len(grounds), 4)), palette))):
            rgb, e = rgb_e[:3], float(rgb_e[3])
            if not 0. <= e <= 1.:
                raise ValueError("Emission must be a fraction")
            if e:
                name = "Glow %02x%02x%02x %.2f" % (*np.rint(rgb*255.).astype(int), e)
                roughness = .91
            else:
                name, roughness = grounds[j]
            pbr = dict(baseColorFactor=[1.-e]*3+[1.], metallicFactor=0.,
                       roughnessFactor=roughness, baseColorTexture=dict(index=0))
            material = dict(name=name, doubleSided=True, pbrMetallicRoughness=pbr)
            if e:
                intensity = np.minimum(1., linear_rgb(rgb)*e/GROUND_RGB[PAPER])
                material.update(emissiveFactor=intensity.tolist(),
                                emissiveTexture=dict(index=0))
            self.doc["materials"].append(material)
        return index

    def primitive(self, tri, color, uv, material):
        # Reverse winding for the Y reflection. Split faces for hard facets
        # consistently across viewers that otherwise smooth shared vertices.
        tri = tri[:, ::-1].astype("<f4")
        normal = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        length = np.linalg.norm(normal, axis=1)
        keep = length > 0.
        if not keep.any():
            raise ValueError("Degenerate mesh primitive")
        normal = normal[keep] / length[keep, None]
        attrs = dict(POSITION=self.accessor(tri[keep].reshape(-1, 3), True, True),
                     NORMAL=self.accessor(np.repeat(normal, 3, axis=0), True),
                     TEXCOORD_0=self.accessor(uv[keep, ::-1].reshape(-1, 2), True),
                     COLOR_0=self.accessor(color[keep, ::-1].reshape(-1, 4), True, color=True))
        return dict(attributes=attrs, material=int(material))

    def node(self, name, primitives, tracks):
        i = len(self.doc["nodes"])
        self.doc["scenes"][0]["nodes"].append(i)
        self.doc["meshes"].append(dict(name=name, primitives=primitives))
        node = dict(name=name, mesh=len(self.doc["meshes"])-1)
        self.doc["nodes"].append(node)
        for path, values in tracks.items():
            values = loop_track(path, values)
            node[path] = values[0].tolist()
            if np.allclose(values, values[0], rtol=0., atol=1.e-6):
                continue
            self.clip["channels"].append(dict(sampler=len(self.clip["samplers"]),
                                               target=dict(node=i, path=path)))
            self.clip["samplers"].append(dict(input=self.times, output=self.accessor(values),
                                               interpolation="LINEAR"))

    def write(self, output):
        self.doc["buffers"] = [dict(byteLength=len(self.data))]
        meta = json.dumps(self.doc, separators=(",", ":"), allow_nan=False).encode("utf8")
        meta += b" " * (-len(meta) % 4)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("wb") as stream:
            stream.write(struct.pack("<4sIII4s", b"glTF", 2, 28+len(meta)+len(self.data),
                                     len(meta), b"JSON"))
            stream.write(meta)
            stream.write(struct.pack("<I4s", len(self.data), b"BIN\0"))
            stream.write(self.data)


def export(output, hybrid=False):
    m = assemble_room(scenery=not hybrid)
    pos, ids, ink, faces = m.arrays()
    chart, sizes, tiles = chart_parts(m)
    glb = Glb()
    materials = glb.materials(ink, tiles)
    color = np.ones_like(ink)
    color[:, :3] = np.minimum(1., linear_rgb(ink[:, :3])/GROUND_RGB[tiles])
    poses = samples(hybrid)
    if poses.shape[1:] != (len(GROUPS), 3, 4) or not np.isfinite(poses).all():
        raise ValueError("Unexpected room pose")
    for i, name in enumerate(GROUPS):
        triangles = faces[ids[faces[:, 0]] == i]
        if hybrid and name in PAPER_GROUPS:
            if len(triangles):
                raise ValueError(f"Unexpected geometry for painted group {name}")
            continue
        if not len(triangles):
            raise ValueError(f"Missing room geometry for {name}")
        points = pos[ids == i]
        center = (points.min(axis=0)+points.max(axis=0))*.5
        pivot = np.asarray(PIVOTS.get(name, center), dtype=float)
        tracks = motion(poses[:, i], pivot)
        which = materials[triangles[:, 0]]
        primitives = []
        for material in np.unique(which):
            f = triangles[which == material]
            local = (pos[f]-pivot) @ UP * METRES
            uv = texture_uv(pos[f], chart[f], sizes[f[:, 0]], tiles[f[:, 0]],
                            lamp=name == "lantern" and abs(ink[f[0, 0], 3]-.85) < .01)
            primitives.append(glb.primitive(local, color[f], uv, material))
        glb.node(name, primitives, tracks)
        if hybrid:
            # glTF packs its node list densely. Preserve the actual TD joint
            # address for tools that reattach the animated mesh to the stage.
            glb.doc["nodes"][-1]["extras"] = dict(paletteIndex=i)
    glb.write(output)
    print(f"{output}: {len(glb.doc['nodes'])} nodes, {m.triangles:,} source triangles, "
          f"{len(glb.clip['channels'])} animated channels, {DURATION:g} s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--hybrid", action="store_true", help="Export only the articulated arms, lantern and stage props")
    args = parser.parse_args()
    output = args.output or Path("Lantern-Hybrid-Actors.glb" if args.hybrid else "Lantern-Room.glb")
    export(output, hybrid=args.hybrid)
