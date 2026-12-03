"""Make a printable single-solid STL: sink parts into the board and boolean-union.
usage: python stl_union.py board.stl parts.stl out.stl   (needs trimesh, manifold3d, numpy)"""
import sys, numpy as np, trimesh
board = trimesh.load(sys.argv[1]); parts = trimesh.load(sys.argv[2])
print('board bounds', board.bounds.tolist()); print('parts bounds', parts.bounds.tolist())
# shift both so board min corner is x0,y(-H..0) preserved from KiCad; just keep coordinates
off = [-board.bounds[0][0], -board.bounds[1][1], 0]   # board min-x -> 0, board max-y -> 0
board.apply_translation(off); parts.apply_translation([off[0], off[1], -0.3])
board.fill_holes(); trimesh.repair.fix_normals(board)
print('board volume?', board.is_volume)
bodies = parts.split(only_watertight=False)
keep = []
for b in bodies:
    if len(b.faces) < 4: continue
    if not b.is_watertight:
        b.fill_holes()
    if not b.is_watertight:
        b = b.convex_hull
    trimesh.repair.fix_normals(b)
    if not b.is_volume: continue
    keep.append(b)
print(len(bodies), 'bodies ->', len(keep))
meshes = [board] + keep
u = trimesh.boolean.union(meshes, engine='manifold')
# drop floating pieces (not touching the board)
comps = u.split(only_watertight=False)
comps.sort(key=lambda m: -m.volume)
print('components', len(comps), [round(c.volume,1) for c in comps[:5]])
out = comps[0]
print('watertight', out.is_watertight, 'winding', out.is_winding_consistent, 'bounds', out.bounds.tolist())
out.export(sys.argv[3])
