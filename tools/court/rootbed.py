"""Reserve soil against the actual near meshes, including nonblocking stones.

This grid is a build-time broad phase for roots. It never replaces the collision
or height data used by the player. The same query is used for herbs and turf.
"""
import cv2
import numpy as np

from survey import COAST_ORIGIN, COAST_SIZE


class RootBed:
    def __init__(self, origin=(COAST_ORIGIN[0], COAST_ORIGIN[2]), extent=COAST_SIZE):
        self.origin = np.asarray(origin, dtype=np.float64)
        self.scale = 10
        side = int(np.ceil(extent*self.scale)) + 1
        self.occupied = np.zeros((side, side), dtype=np.uint8)
        self.sealed = False

    def reserve(self, label, vertices, placements):
        if self.sealed:
            raise ValueError('All footprints must be placed before planting')
        if label.startswith('tree'):
            # Only the collar, never the canopy or the fans of buried roots.
            vertices = vertices[(vertices[:, 1] > .185) & (vertices[:, 1] < .82)]
        elif not label.startswith(('ledge', 'rim', 'rock')):
            return
        hull = cv2.convexHull(np.ascontiguousarray(vertices[:, (0, 2)], dtype='f4'))
        if hull is None or len(hull) < 3:
            raise ValueError(f'No ground polygon for {label}')
        # Match the packed float transforms in Woods.inl. The world axes are
        # X,Z here, and rotation is clockwise when viewed from above.
        p = np.asarray(placements, dtype='<f4').astype(np.float64)
        c, s = np.cos(p[:, 3:4]), np.sin(p[:, 3:4])
        u, v = p[:, 4:5]*hull[:, 0, 0], p[:, 6:7]*hull[:, 0, 1]
        x = p[:, 0:1] - self.origin[0] + c*u + s*v
        z = p[:, 2:3] - self.origin[1] - s*u + c*v
        coordinates = np.rint(np.stack((x, z), axis=-1)*self.scale).astype('i4')
        for polygon in coordinates:
            cv2.fillConvexPoly(self.occupied, polygon, 1)

    def seal(self, clearance):
        if self.sealed:
            raise ValueError('Footprints are already padded')
        r = int(np.ceil(clearance*self.scale))
        if r:
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
            cv2.dilate(self.occupied, kernel, dst=self.occupied)
        self.sealed = True
        return self

    def open(self, x, z):
        if not self.sealed:
            raise ValueError('Set root clearance before sampling')
        i = np.rint((x-self.origin[0])*self.scale).astype(np.int32)
        j = np.rint((z-self.origin[1])*self.scale).astype(np.int32)
        last = len(self.occupied)-1
        return ((i >= 0) & (j >= 0) & (i <= last) & (j <= last)
                & (self.occupied[j.clip(0, last), i.clip(0, last)] == 0))


def grass_bed(folder):
    from specimens import specimens
    bed = RootBed()
    for name, _, lods, placements in specimens(folder):
        bed.reserve(name, lods[0][0], placements)
    # Each stalk starts up to 23.5 cm from its seed, plus root width, grid
    # rounding and wind. No circular halo around a long, thin slab.
    return bed.seal(.299)
