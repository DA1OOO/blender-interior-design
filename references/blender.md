# Blender workflow

The [bundled tools](tools.md) support modeling, inspection and rendering. Use the actual scene for geometric checks and stills. Clearly identify any illustrative images created outside the scene.

## Start or resume a scene

- Open a copy of a trusted file. Review dependencies, units, scenes, cameras, collection instances and recent manual edits. A build script may predate the last changes. Review scripts before running them. Protect the original from scene resets, name collisions and material replacements.
- Establish axes, origin and units. Build the floor outline and check its proportions and corners before adding walls. Parameterize wall thickness, story height, openings and offsets. Drive jambs, lintel and door leaf from one opening definition.
- Organize the building, fixtures, furniture, lights, cameras and measurement markers separately. Use stable names. Overlay the plan and top view to check boundaries. Use a view copy for hidden ceilings or cutaway walls. Retain the intact model for interior views and lighting studies.
- Test imported assets in isolation. Check units, orientation, origin, lowest point, hierarchy, normals, textures and dimensions. Evaluate modifiers, instances and nested transforms in world space. Avoid applying scale twice.

## Render comparable views

Choose an orthographic camera for plan comparisons and a perspective camera at the intended viewer's eye height for interior views. Avoid exaggerating space with extreme wide angles. Test proportions, occlusion, joints and movement in a low-cost clay preview first.

Apply textures at real scale. Inspect grain direction, repetition, roughness, bevels and light sources. Label daylight as illustrative when location, orientation or time is unknown.

For comparisons, lock the camera position, orientation, focal length, crop, color management and exposure unless a setting is the subject of the comparison. Record settings. Review a preview before final output. Check finished frames for intersections, floating parts, missing textures, implausible reflections and misleading occlusion.

## Verify and hand off

Reopen saved work in a fresh process. Compare actual dimensions with inputs, check for unintended changes, verify retained manual edits and inspect dependencies, logs and final views. Distinguish numerical modeling tolerances from site tolerances. Resolve paths relative to the project or pack assets where permitted. Remove sensitive metadata from any shareable copy.
