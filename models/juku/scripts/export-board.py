"""Extract the pinned Juku KiCad placement and local pad centres for DAC."""
import hashlib
import json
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


source = Path(sys.argv[1]).read_bytes()
parts = sorted(extract(source.decode()), key=lambda part: part['ref'])
assert len({p['ref'] for p in parts}) == len(parts) == 324
assert {p['ref'] for p in parts if p['ref'].startswith('D') and not p['fitted']} == {
    f'D{i}' for i in [*range(17, 23), *range(60, 84)]}
print(json.dumps(dict(sha256=hashlib.sha256(source).hexdigest(),
                      width=310, depth=266, thickness=1.6, parts=parts),
                 ensure_ascii=False, separators=(',', ':')))
