# Juku models

Canonical home of the models moved from `ddanila/juku` on 2026-10-13.
Original geometry, STLs, photos, scripts and notes were preserved;
[migration.json](migration.json) records their source commit and hashes.

**Physical verification:** the keycap is printed and verified. The top case,
bottom case (including split panels) and legs are not yet confirmed.
See the [collection status catalogue](../../MODEL-STATUS.md).

OpenSCAD models for restoring and reproducing parts of the Juku computer.
Technical dimensions and modeling details are in [NOTES.md](NOTES.md).

> [!NOTE]
> This project is an experiment in creating medium-complexity 3D models
> with an LLM. The OpenSCAD code was written through Codex with almost no
> manual code edits.

## Models

### Keycap

The keycap has a dished top, rounded chamfered sides, a central spring rod,
contact pushers, and side latches that clip into the switch housing.

|  | Top | Bottom |
| --- | --- | --- |
| Original | ![Top of an original Juku keycap](keycap/original-top.jpg) | ![Bottom of an original Juku keycap](keycap/original-bottom.jpg) |
| Render | ![Top keycap render](keycap/preview-top.png) | ![Bottom keycap render](keycap/preview-bottom.png) |
| Print | ![Top of the printed keycap](keycap/printed-top.jpeg) | ![Bottom of the printed keycap](keycap/printed-bottom.jpeg) |

- Source: [`keycap/juku-keycap.scad`](keycap/juku-keycap.scad)
- Printable model: [`keycap/juku-keycap.stl`](keycap/juku-keycap.stl)

### Bottom Case

The bottom part of the computer case includes the PCB opening and guide,
leg mounting holes, and reinforced PCB support mounts.

| Interior | Underside (logo) | Rear edge (supports) |
| --- | --- | --- |
| ![Bottom case interior render](bottom-case/preview.png) | ![Bottom case underside render with logo](bottom-case/preview-logo.png) | ![Bottom case rear-edge render showing guide rails and support bosses](bottom-case/preview-supports.png) |

- Source: [`bottom-case/juku-bottom-case.scad`](bottom-case/juku-bottom-case.scad)
- Printable model: [`bottom-case/juku-bottom-case.stl`](bottom-case/juku-bottom-case.stl)

### Top Case

The top case is an open-bottom shell with a sloped keyboard face, keyboard
opening, side-wall chamfers, rear ventilation slots, a recessed logo area,
LED opening, and switch access opening.

| Exterior | Interior |
| --- | --- |
| ![Top case exterior render](top-case/preview.png) | ![Top case interior render](top-case/preview-bottom.png) |

- Source: [`top-case/juku-top-case.scad`](top-case/juku-top-case.scad)
- Printable model: [`top-case/juku-top-case.stl`](top-case/juku-top-case.stl)

### Legs

The rubber legs are simple stepped push-in feet matched to the bottom-case
mounting holes.

| Render |
| --- |
| ![Leg render](legs/preview.png) |

- Source: [`legs/juku-leg.scad`](legs/juku-leg.scad)
- Printable/reference model: [`legs/juku-leg.stl`](legs/juku-leg.stl)
- Assembly check: [`assembly/juku-bottom-with-legs.scad`](assembly/juku-bottom-with-legs.scad)

## Commands

```bash
# Open a model for interactive inspection.
./scripts/open-keycap.sh
./scripts/open-bottom-case.sh

# Validate both models without changing committed artifacts.
./scripts/check-render.sh

# Regenerate committed STL files and previews.
./scripts/export-stls.sh
./scripts/render-previews.sh

# Export the bottom-case XY projection for LibreCAD.
openscad-nightly \
    -o bottom-case/projection-xy.dxf \
    bottom-case/projection-xy.scad
```

## Museum assembly

The [web exporter](scripts/export-web.py) uses the committed STL files and the
[Juku keyboard contact map](https://github.com/ddanila/dac-emulation/blob/5677157c36e15a5245727d66d2f091ab26df6802/machines/juku/keyboards.json).
Run from this directory with Python 3.12 and the DAC checkout alongside
`3d-models`. The output uses metres and Y up. DAC draws the bilingual legends
from the contact metadata. Both Shift caps close the same contact.

```sh
uv run --with trimesh==5.2.6 --with numpy==2.5.5 --with fast-simplification==0.2.0 \
  scripts/export-web.py ../../../dac/public/emulator/juku-keyboards.json \
  ../../../dac/public/models/juku/juku.glb
```

The upper shell measures 352 × 295 mm in CAD. Centre the 340 × 290 mm base
under it, place the feet on the mounting holes and use the 41 mm rise over
152 mm for the keyboard slope. The measured row openings and 17 mm cap
allow an 18 mm horizontal pitch. The [keyboard close-up](https://arvutikogu.weebly.com/juku.html)
shows the stagger, wide keys, bilingual legends and E5101 badge. The
[owner photographs and survey](https://github.com/ddanila/8080-cosim/tree/c5f8f766183b29f5dbaecdebeee638d71b624d95/ref/photos/juku-pcb-2)
show the connector order, rear Reset and video socket. See
`PXL_20260519_201953688.jpg` for the reset end and
`x3-bracket-face-20260722.jpg` for X3 beside X4.

The base alignment, cap travel, wide cap profiles, colours and connector
spacing are visual estimates. Socket faces are simplified. The assembly
does not establish fit on a particular specimen or model the electronics.

## Processor module 7.102.158

Export the component placements separately for the museum's removable top
assembly. From this directory with sibling checkouts, use Python 3.

```sh
python3 scripts/export-board.py ../../../8080-cosim/kicad/juku.kicad_pcb > ../../../dac/src/juku-board.json
```

The [source board](https://github.com/ddanila/8080-cosim/blob/c5f8f766183b29f5dbaecdebeee638d71b624d95/kicad/juku.kicad_pcb)
uses KiCad's tab-indented serialization. The exporter checks the 324
footprints and the empty ROM and DRAM rows. Coordinates are millimetres
from the rear left, with +z towards the typist. Pad centres are relative
to the footprint origin before rotation about +Y. Use the component and
solder mosaics from the same revision's docs/photo-registration directory
in the same 310 × 266 mm frame. The board sits approximately 21 mm from
the shell's left edge. Component heights and wire paths are illustrative.

For each DIP centre the exporter applies the board-to-panorama transform
and inverts each original-to-panorama transform. It selects the component
and solder tiles with the most clearance from the image edges. The links
use all 21 grid photographs retained in the source repository's Git LFS.
