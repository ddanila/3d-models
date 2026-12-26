"""Extract the pinned Juku KiCad placement and local pad centres for DAC."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys


def position(block):
    fields = re.search(r'\(at ([^)]*)\)', block)[1].split()
    return [round(float(n), 3) for n in fields]


def extract(source):
    # KiCad's tab-indented serialization. Stop at each top-level close to
    # exclude board graphics and routing after the last footprint.
    for block in source.split('\n\t(footprint "')[1:]:
        block = block.split('\n\t)')[0]
        name = block.split('"')[0]
        ref, value = re.findall(r'property "(?:Reference|Value)" "([^"]*)"', block)[:2]
        x, y, *rotation = position(block)
        pads = [position(p)[:2] for p in block.split('(pad "')[1:]]
        assert pads and 0 <= x <= 310 and 0 <= y <= 266, ref
        if name.startswith('DIP-'):
            assert int(name.split('_')[0][4:]) == len(pads)
        yield dict(ref=ref, value=value, footprint=name, x=x, z=y,
                   angle=rotation[0] if rotation else 0,
                   fitted=' dnp' not in block, pads=pads)


def best_tile(x, z, group, registration, panorama):
    """Choose the frame with the most margin around the package centre."""
    a, b, c, d, e, f, g, h, i = registration[group]['board_to_panorama_homography']
    w = g*x + h*z + i
    u, v = (a*x + b*z + c)/w, (d*x + e*z + f)/w

    def margin(filename):
        # Invert the photo homography at this point. All 21 grid photos
        # are 4080 by 3072 in the recorded orientation.
        a, b, c, d, e, f, g, h, i = images[filename]['original_to_panorama_homography']
        a, b, c = a-u*g, b-u*h, u*i-c
        d, e, f = d-v*g, e-v*h, v*i-f
        px, py = (c*e-b*f)/(a*e-b*d), (a*f-c*d)/(a*e-b*d)
        return min(px, 4080-px, py, 3072-py)

    images = panorama[group]['images']
    best = max(images, key=margin)
    assert margin(best) > 0, (x, z, best)
    return Path(best).name


pcb = Path(sys.argv[1])
source = pcb.read_bytes()
photos = pcb.parent.parent / 'docs/photo-registration'
registration = json.loads((photos / 'board-registration.json').read_text())['groups']
panorama = json.loads((photos / 'panorama-registration.json').read_text())['groups']
parts = sorted(extract(source.decode()), key=lambda part: part['ref'])
assert len({p['ref'] for p in parts}) == len(parts) == 324
assert {p['ref'] for p in parts if p['ref'].startswith('D') and not p['fitted']} == {
    f'D{i}' for i in [*range(17, 23), *range(60, 84)]}
for p in parts:
    if p['footprint'].startswith('DIP-'):
        dx, dz = (sum(axis)/len(axis) for axis in zip(*p['pads']))
        angle = math.radians(p['angle'])
        x = p['x'] + dx*math.cos(angle) + dz*math.sin(angle)
        z = p['z'] - dx*math.sin(angle) + dz*math.cos(angle)
        for side in ('component', 'solder'):
            p[side] = best_tile(x, z, side+'_grid', registration, panorama)

print(json.dumps(dict(sha256=hashlib.sha256(source).hexdigest(),
                      width=310, depth=266, thickness=1.6, parts=parts),
                 ensure_ascii=False, separators=(',', ':')))
