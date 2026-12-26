"""Export the measured Juku shells with a contact-addressable keyboard."""
from pathlib import Path
import json
import sys
import numpy as np
import trimesh as tm

root = Path(__file__).resolve().parents[1]
layout = json.loads(Path(sys.argv[1]).read_text())['layouts']['juku']['keys']
ids = {k['label']: k['id'] for k in layout}
scene = tm.Scene()
# CAD millimetres, front left origin to glTF metres, Y up.
basis = np.array([[1,0,0,-176], [0,0,1,3], [0,-1,0,147.5], [0,0,0,1000]]) / 1000
slope = 41/152
tilt = tm.transformations.rotation_matrix(np.arctan(slope), [1,0,0])
cream, dark, black = 'cabb98', '302f2b', '181913'


def place(name, mesh, location, color, angled=False, **extras):
    transform = basis @ tm.transformations.translation_matrix(location)
    if angled:
        transform = transform @ tilt
    if isinstance(mesh, str):
        geometry = mesh
    else:
        geometry = name
        mesh.visual = tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            baseColorFactor=[round(255*(v/255)**2.2) for v in bytes.fromhex(color)]+[255], roughnessFactor=.69, metallicFactor=0))
        scene.geometry[geometry] = mesh
    scene.graph.update(frame_to=name, matrix=transform, geometry=geometry, metadata=extras)


def cad(part):
    return tm.load(root/('legs' if part == 'leg' else part)/('juku-'+part+'.stl'))


def box(name, size, pos, color, **opts):
    place(name, tm.creation.box(size), pos, color, **opts)


place('lid', cad('top-case'), (0,0,18), cream)
place('base', cad('bottom-case'), (6,2.5,0), dark)
for x in (21,331):
    for y in (17.5,277.5):
        place(f'foot_{x}_{y}', cad('leg'), (x,y,0), black)
box('keyboard_well', (300,122,2), (176,81,27+81*slope-5), black, angled=True)
box('badge', (78,14.8,1), (248.5,126.5,27+126.5*slope), '302121', angled=True)
place('lamp', tm.creation.cylinder(radius=2.7,height=2,sections=24),
      (279,130.5,28+130.5*slope), '692b20', angled=True)

# Left edge and key units in the six measured openings, from front to back.
rows = [
    (50, ['LAT/RUS','←','→','Space','↑','↓','Delete']),
    (41, ['Shift',*'ZXCVBNM,./','; +','Shift']),
    (32, ['Ctrl','Caps',*'ASDFGHJKLöä',': *','Return']),
    (28, ['Tab',*'QWERTYUIOPüõ','[ {','] }']),
    (37, ['Esc',*'1234567890-','Ю @','\\ ^','Erase']),
    (55, [f'F{i}' for i in range(1,9)])]
units = {'Space':8,'Tab':2,'Return':2,'Shift':2}
assert set(ids) == {key for _, row in rows for key in row}
cap = cad('keycap')
# Collapse sub-millimetre tessellation before reducing the dished keycap.
cap.merge_vertices(digits_vertex=1)
cap.update_faces(cap.nondegenerate_faces())
cap.remove_unreferenced_vertices()
cap = cap.simplify_quadric_decimation(face_count=750)
shared = {}
for r, (left, row) in enumerate(rows):
    x, y = left, 36 + r*18
    for i, key in enumerate(row):
        width = units.get(key, 1)
        name = f'key_{ids[key]}' + ('_right' if key == 'Shift' and i else '')
        if width not in shared:
            mesh = cap.copy()
            mesh.vertices[:,0] += np.sign(mesh.vertices[:,0]) * (width-1)*9
            shared[width] = name
        else:
            mesh = shared[width]
        place(name, mesh, (x+9*width, y, 25+y*slope), '19191b', angled=True,
              contact=ids[key], legend=key, units=width)
        x += 18*width
    assert x-left == [252,270,288,288,270,144][r]

# Rear-facing sockets, approximate envelope and spacing from the owner photos.
box('bracket', (300,3,12), (176,292,12), '242122')
for n, x, cols, rows, color in [(1,74,32,3,'27517b'),(2,152,15,2,'285883'),
                               (3,201,6,2,'753c2a'),(4,250,8,3,'945338')]:
    width = cols*2.54+5
    if n == 4:
        box('socket_trim', (width+12,5,12), (x,294,12), 'bd9e72')
        for side in (-1,1):
            box('fastener_'+str(side), (2,1,2), (x+side*16,297,12), black)
    box(f'X{n}', (width,6,10), (x,295,12), color)
    holes = [tm.creation.box((1.45,.5,1.55)).apply_translation(
             [(i-(cols-1)/2)*2.54+(1.27 if n == 4 and j == 1 else 0),0,(j-(rows-1)/2)*2.54])
             for i in range(cols) for j in range(rows) if (n,i,j) != (4,7,1)]
    place(f'contacts_{n}', tm.util.concatenate(holes), (x,298,12), black)
for x in (292,311):
    for radius, y, color in [(6,295,'b6b4a9'),(4.5,296,black),(3,297,cream if x==311 else dark)]:
        socket = tm.creation.cylinder(radius=radius,height=7,sections=24)
        socket.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
        place('reset_button' if (x,y)==(311,297) else f'socket_{x}_{y}', socket, (x,y,12), color)

scene.export(sys.argv[2], file_type='glb', include_normals=False)
