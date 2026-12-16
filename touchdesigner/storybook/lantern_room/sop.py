"""Build the rest mesh once. Named group indices address the live palette."""
# TouchDesigner supplies these symbols in one DAT. The GLB exporter imports
# this same assembly function from the individual Python modules.
if 'Mesh' not in globals():
    from .model import Mesh, GROUPS
    from .warden import build_warden
    from .bearer import build_bearer
    from .sanctum import build_sanctum
    from .props import build_props

def assemble_room(scenery=True):
    m=Mesh()
    if scenery:
        build_warden(m)
    build_bearer(m, paper_cape=not scenery)
    if scenery:
        build_sanctum(m)
    build_props(m,scenery=scenery)
    return m

def onCook(s):
    s.clear()
    for att in ('Cd','uv'):
        s.pointAttribs.create(att)
    # The keeper's interleaved 2D layers are drawn by their own Script SOP.
    m=assemble_room(scenery=False)
    for name,verts,faces,rgba in m.parts:
        pts=[]
        col=(*rgba[:3],1.)
        channels=(float(GROUPS.index(name)),rgba[3],0.)
        for x,y,z in verts.tolist():
            pt=s.appendPoint()
            pt.P=((x-640.)*.01,(640.-y)*.01,z*.01)
            pt.uv=channels
            pt.Cd=col
            pts.append(pt)
        for indices in faces:
            f=s.appendPoly(len(indices),closed=True,addPoints=False)
            for j,idx in enumerate(indices):
                f[j].point=pts[idx]
