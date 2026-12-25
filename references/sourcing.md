# Source and test interior assets

Use this guide for models, materials, lighting and reference-based customization. Work in a project folder outside the skill. Use generic search descriptions. Keep private plans, photos and measurements local.

## Search by shape and constraints

- Read the selected layout and furniture schedule. Record maximum dimensions, orientation, contact surfaces, moving parts and nearby clearance requirements before shopping for models.
- Break a reference into object type, silhouette, construction, materials and distinctive features. Translate those into short English queries. Start with the object, then vary one feature at a time. A style label alone rarely identifies the right shape.
- Search a suitable source such as [Poly Haven models](https://polyhaven.com/models), [textures](https://polyhaven.com/textures) or [HDRIs](https://polyhaven.com/hdris). Try a manufacturer library or another permitted catalog if needed. For an exact retail product, verify dimensions against its technical drawing. A visually similar mesh cannot establish the product's dimensions.
- Open the source pages. Compare actual previews. For each serious candidate record the source URL, creator, preview link, applicable terms and attribution, available formats, units, texture sizes, remaining work and why it fits or fails. Distinguish a model listing from a purchasable product. If search is unavailable, give the queries and mark candidates unverified.
- Prefer reuse when shape and joints already match, material changes for finish differences, local rebuilding for distinct geometry and parametric construction for tightly fitted pieces. Avoid paying for or downloading restricted content without authorization.

## Poly Haven tools

The catalog helper uses the [public API](https://polyhaven.com/our-api). Search retrieves the selected catalog and ranks keywords locally. Open the returned source page to check appearance. Partial matches are included. The files URL lists formats and resolutions. Verify the [asset license](https://polyhaven.com/license) and record Poly Haven as the source. Website previews and downloadable assets may have different terms.

Run in a separate project directory. Replace the illustrative query and ID with the current selection. Python 3.9+ is sufficient for the catalog. Blender is needed for sampling.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/blender-interior-design"
python3 -B "$S/scripts/catalog.py" search "wood side table"
python3 -B "$S/scripts/catalog.py" search "linen" --kind textures
python3 -B "$S/scripts/catalog.py" search "overcast" --kind hdris
python3 -B "$S/scripts/catalog.py" fetch side_table_01 --resolution 1k --out candidate
```

The fetch command supports Poly Haven glTF models only. It keeps buffers and texture paths together, checks provider sizes and transfer digests, and records source data and local hashes in `source.json`. Start with an available preview resolution. The helper limits a model to 256 MiB and 200 files. Use a fresh output folder. Review any download failure before changing providers or formats.

For third-party models, use a trusted vendor download. Preserve the directory containing the glTF, binary buffers and textures. Check embedded and external resources in GLB files. Inspect archives before extracting and reject unexpected paths, scripts and executables. Use local data files from trusted sources. For textures and HDRIs, select the needed map or environment file from the source page, download it under its applicable terms and record the resolution, URL and license. Keep originals separate from derived assets.

## Import and measure a sample

Use a trusted static glTF or GLB. Run the doctor command in the [tools guide](tools.md) to locate Blender. Set BLENDER to the executable path if it is outside PATH. Supply an optional space envelope in world X, Y, Z millimeters, aligned with the imported orientation. Omit it if the orientation or available space is uncertain.

```sh
"${BLENDER:-blender}" -b --factory-startup -Y --python-exit-code 1 \
  -P "$S/scripts/sample.py" -- candidate/model.gltf --out review
python3 -B "$S/scripts/studio.py" inspect review/sample.blend
```

- For an envelope comparison append `--space-mm X Y Z` with three positive numbers to the sample command. The report measures mesh extents at the imported pose and flags excess by axis. Check the actual facing direction before treating axes as width and depth. Recompute after rotation. No automatic rescaling is performed.
- Inspect `report.json`, `clay.png`, `material.png` and the reopened sample. Check the original lowest point, grounded position, object hierarchy, selectable components, material slots and missing resources. The sample process moves the lowest mesh point to zero. Wall-mounted or suspended objects need an explicit mounting datum at placement.
- The sample contains packed resources. Only redistribute it where allowed. Keep the preview camera and lights out of the furnished scene. For other formats use an appropriate isolated importer and repeat the same checks.

## Finish, customize and place

- Check texture color spaces and channels. Use color data for base color and non-color data for roughness, metallic and normal maps. Verify the provider's channel layout before splitting packed maps. Confirm normal orientation, UV scale and wood grain. For environment lighting connect the selected HDRI through an Environment Texture to the world background and record mapping rotation, strength and exposure.
- Make a named sample collection. Keep an untouched reference. Name rebuilt parts, isolate changes and create exploded views on a copy. Inspect orthographic views and wireframe overlays for interference and joint gaps. Separate silhouette-defining curves from edge bevels. Compare using identical light and framing.
- Test a collection instance before replacing proxies. Align its floor or mounting point and forward direction. Do not multiply a proxy's dimensions into the real model's scale. Keep placement transforms independent. Edit shared geometry once, and duplicate the source before making a local variation.
- Check evaluated extents, doors, drawers, routes and sightlines after placement. Flag mismatches and preserve the baseline. Add asset IDs, license evidence, modifications, local relative paths, instance names and verification results to the project record.
