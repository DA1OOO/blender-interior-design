# Running the example and tests

The sample uses a table, a chair and a counter. Its dimensions are fictional and independent of the apartment on the front page.

For an apartment project, start with the [full workflow](../references/workflow.md). For third-party models, see [catalog search, download and Blender import](../references/sourcing.md).

## Command-line installation

Run the following command from a terminal with Codex installed.

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo DA1OOO/blender-interior-design --ref skill --path blender-interior-design --method download
```

Open a fresh Codex session. The install branch contains the skill and practice data only. All showcase images stay on `main`. The examples run from either the installed folder (`${CODEX_HOME:-$HOME/.codex}/skills/blender-interior-design`) or the repository root.

- **Plans and measurements** use Python 3.9+ and its standard library.
- **3D work** requires Blender, tested with 4.5.17 LTS. Put Blender on PATH or set the `BLENDER` environment variable to its executable. The scripts also check common macOS locations.
- No separate Blender skill or add-on is required.

Try this in Codex with the example file attached.

> Use $blender-interior-design to compare the two states in dining.json. Show both plans at the same scale. Mark the two surfaces you measured, tell me how much space the chair takes away and list anything the model leaves out.

## Run the example

Run this in a terminal from either directory above. You can do this without Codex or Blender.

```sh
python3 -B scripts/layout.py examples/dining.json --svg views
```

| Output | Counter edge | Nearest chair edge | Gap |
| --- | ---: | ---: | ---: |
| `views/base.svg` | 600 mm | 1,600 mm | **1,000 mm** |
| `views/pulled.svg` | 600 mm | 1,200 mm | **600 mm** |

Open both SVGs. The chair moved 400 mm toward the counter. To try a different pull distance, change `-400` in a copy of the JSON and choose a fresh output directory. The gap is measured along X between those two boxes. A cabinet handle, another object in the aisle or the person sitting down could change the usable space.

<details>
<summary>Build and render the two states in Blender</summary>

```sh
python3 -B scripts/studio.py doctor
python3 -B scripts/layout.py examples/dining.json --build models
python3 -B scripts/studio.py inspect models/pulled.blend
python3 -B scripts/studio.py render models/base.blend --frames 1 --out preview/base --scale 50 --samples 8
python3 -B scripts/studio.py render models/pulled.blend --frames 1 --out preview/pulled --scale 50 --samples 8
```

Open `models/base.blend` and `models/pulled.blend` to edit the objects. Each model is reopened in a fresh Blender process. Its `.verified.json` records how closely the saved geometry matches the input. This checks the model only. Site measurements still need a separate check.

</details>

## Guides and checks

[Skill instructions](../SKILL.md) · [Survey](../references/survey.md) · [Layout decisions](../references/design.md) · [Blender workflow](../references/blender.md) · [JSON format and CLI](../references/tools.md) · [Blank project brief](../assets/brief.md)

From the main repository root, run `python3 -B -m unittest discover -s tests` for the geometry and input checks. Keep real plans, photographs, logs and renders outside the repository. Use trusted Blender files. The example measures selected pairs only. It cannot certify a walking route, construction safety or code compliance.
