# Tools and input format

Use Python 3.9+ with the standard library. Blender is optional for 2D work. The 3D workflow has been tested with Blender 4.5.17 LTS. Run commands in a separate project workspace. Choose a new directory for each output. Keep project data outside the skill.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/blender-interior-design"
python3 -B "$S/scripts/studio.py" doctor --disk .
```

Set BLENDER to a trusted executable or let the scripts check PATH and standard macOS locations. Still renders do not require FFmpeg. Only open trusted files and review scripts before running them.

## Prepare a layout

Copy the [working example](../examples/dining.json) to the project directory as `plan.json`. Use UTF-8 JSON. Replace the sample data with project measurements. The following schema illustrates the fields. Substitute actual strings and numbers.

```text
{
  "unit": "<mm, cm or m>",
  "parts": [
    ["<unique name>", "<kind>", [x,y,z], [sizeX,sizeY,sizeZ], "<six hex digits>"]
  ],
  "moves": {"<state>": {"<movable object>": [dx,dy,dz]}},
  "gaps": [["<first object>","<second object>","<axis>"]]
}
```

- Use a single unit. Each part extends from its minimum corner along positive X, Y and Z. Z points up. Names must fit in 60 UTF-8 bytes. Kinds are `floor`, `wall`, `fixture` and `furniture`. Leave openings between wall segments. Record unconfirmed dimensions separately.
- Both `moves` and `gaps` are optional. State names use lowercase ASCII letters, digits, underscores and hyphens. The original state is `base`. Each state translates furniture independently from that original position. Use separate inputs for changes to fixed geometry, object lists or orientation. Irregular shapes, rotations and detailed models need project-specific geometry.
- A gap along `x`, `y` or `z` is defined only when projections on both other axes overlap. Otherwise the result is null. Contact gives zero clearance. Penetration is reported separately. The `overlapping_boxes` list may include intentional intersections. Pairwise gaps ignore intervening obstacles. The script cannot check room containment, find the narrowest point on an entire route or determine regulatory compliance.

```sh
python3 -B "$S/scripts/layout.py" plan.json --svg views > distances.json
python3 -B "$S/scripts/layout.py" plan.json --build models
```

Omit both flags for measurements alone. Results are in millimeters. SVG plans share a frame. The default wall cut is 1100 mm above the datum. Set `--cut-mm` to change it. Other objects appear as footprints. Check openings, overlaps, labels and dimension lines before sharing a plan.

The build command creates a new scene for each state and saves editable Blender files, an input snapshot, reports and logs. Each model is reopened in a fresh process to check world-space bounding boxes. A matching `.verified.json` records the results. The 0.1 mm threshold checks numerical agreement only. A full-height lintel may mask an opening in a top render. Review the logs if a check fails. A missing report means verification is incomplete.

## Inspect, render and extend

```sh
python3 -B "$S/scripts/studio.py" inspect models/base.blend > scene.json
python3 -B "$S/scripts/studio.py" render models/base.blend --frames 1 --out preview --scale 50 --samples 8
```

Use the actual frame and file names. Select existing cameras or scenes with `--camera` or `--scene`. Inspection and rendering disable automatic script execution. Some drivers or add-ons may fail to evaluate. Check standard error and the rendered image. Inspection files and render manifests can contain local paths. Keep them in the project workspace.

For detailed geometry, copy `scripts/kit.py` to the project and import it in Blender's Python environment. Use `stage` for scene settings, `surface` for materials, `mesh` and `box` for geometry, and `panel` and `camera` for lighting and framing. The box helper takes a center and three dimensions. Layout JSON uses a minimum corner. Save and reopen custom builds independently for verification.
