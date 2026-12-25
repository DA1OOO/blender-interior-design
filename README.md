# Blender Interior Design

Give Codex a floor plan and build an editable home in Blender. Try a longer table, move the cabinets or change which way a door swings. Keep working in the same scene.

<p align="center"><img src="docs/images/apartment.png" width="600" alt="An apartment furnished in Blender, seen from above"></p>

**On a floor plan, the dining chairs are always tucked in.**

By the time you bring the last dish out of the kitchen, everyone’s already sitting down.

| Chairs tucked in | Lower left chair pulled out |
| :---: | :---: |
| ![An open aisle between the table and kitchen counter](docs/images/chair-in.png) | ![A chair now occupies part of the aisle](docs/images/chair-out.png) |

How much room do you have to squeeze past? Ask Codex to draw a dimension line from the chair back to the nearest cabinet handle. You can see right away if it stopped at the cabinet door and missed the handle.

## Install

Paste this into Codex. The download excludes the gallery images.

> Use $skill-installer to install the `blender-interior-design` folder from the `skill` branch of https://github.com/DA1OOO/blender-interior-design.

## Try it

Start a new session and attach your floor plan. The 2D tools require Python 3.9+. For 3D work, install Blender too.

> Use $blender-interior-design to compare two layouts. Keep the table as drawn in the first and rotate it 90 degrees in the second. In each layout, pull the chair nearest the kitchen back 40 cm. Mark the gap between the chair back and the counter. Show both plans at the same scale and tell me which missing dimensions I need to measure.

[Try the sample without a floor plan](docs/guide.md) · [From site measurements to furniture](docs/project.md) · [Skill instructions](SKILL.md)

## License

[GPL-3.0-or-later](LICENSE) covers the code, skill instructions, documentation text and example data. Gallery images are excluded. See [NOTICE](NOTICE).
