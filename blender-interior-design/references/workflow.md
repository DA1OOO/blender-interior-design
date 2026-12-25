# From a floor plan to a reusable interior

Use the steps that apply. Reuse the user's current artifacts and start at the first unresolved decision. Pause at a requested review point or when a missing fact changes the outcome. Never substitute sample dimensions for a real site.

## 1. Prepare and reconcile the survey

1. **Produce a field sheet.** Follow [Survey and measurements](survey.md). Trace the original orientation, walls, windows, door swings, recesses, shafts and fixed equipment. Remove decorative layers, furniture and dimension labels from the writing copy. Supply an editable SVG, a print-ready sheet and a separate dimension schedule. Check the actual print scale. On return, match handwritten marks to specific faces, flag crossed-out or ambiguous readings and preserve both source units. Leave unmeasured spans open.

## 2. Define how people use the space

2. **Build the brief.** Ask the most consequential unresolved question first and explain what the answer would change. Cover occupants, routines, simultaneous activities, retained items, fixed services, access, budget and timing as relevant. Resolve conflicting priorities with the user. Record requirements, preferences, unknowns and measurements in a project copy of the [brief](../assets/brief.md). Keep reusable procedures separate from household decisions.

## 3. Build an editable shell

Use the [Blender workflow](blender.md). For a complex plan, validate a representative area before repeating the method.

3. **Check a first room.** Confirm the Blender executable and version. Model the floor outline with recesses and projections accounted for once. Save the script, model and overhead view. Reopen the file and compare geometry with the survey. Diagnose errors and rerun on a copy.
4. **Join the rooms.** Choose a stable origin and elevation. Convert verified measurements to one working unit. Name floors by room, distinguish uncertain edges and overlay a true orthographic view on the source drawing using common control points. Check shared boundaries, closure and the dimension schedule.
5. **Add walls and openings.** Parameterize wall thicknesses, heights, offsets and opening dimensions. Give moving leaves real pivots. Group floors, walls, openings and ceilings separately. Keep the intact shell for interiors and a linked cutaway or view copy for plan review. Check openings against the drawing and preserve the empty model as a baseline.

## 4. Compare layouts in use

Follow [Space planning](design.md). The [layout utility](tools.md) handles simple boxes. Use project-specific Blender geometry for irregular outlines, articulated parts and detailed measurements.

6. **Block out the layout.** Fix services and retained equipment first. Use independent objects at the proposed outer dimensions. Record allowed movement, rotation, clear zones and unknown dimensions. Distinguish provisional objects visually.
7. **Compare alternatives.** Duplicate the baseline, change the decision under review and preserve the other constraints. Show aligned views with numerical differences. Report any shortfall without scaling down the furniture.
8. **Trace real routes.** Compare stored, occupied and simultaneous-use states. Check turns and bottlenecks at relevant heights. Mark dimension endpoints, the limiting objects and the narrowest confirmed space. A pairwise measurement alone cannot establish a clear route.
9. **Check moving hardware.** Model the full travel of doors and drawers, including handles. Test interacting states, refine the sampling near first contact and minimum separation, and show the critical frame. Label sampling limits. Export a room-by-room furniture schedule with object ID, orientation, footprint, available height, use clearances and unresolved constraints.

## 5. Source, fit and refine furniture

Follow [Asset sourcing](sourcing.md) for actual search, download and Blender commands.

10. **Find candidates.** Translate references into search terms. Compare a shortlist against the schedule, with source pages, previews, licenses, formats and reasons to reuse, adapt or build.
11. **Test an isolated sample.** Import at native scale, check dependencies, ground contact, orientation, component structure and measured dimensions. Save a separate editable sample and matched clay and material previews. Flag excess by axis before replacing anything.
12. **Customize one item.** Map requested changes to named parts. Preserve the footprint and untouched parts. Compare the source, revision and an exploded copy showing what can be edited.
13. **Inspect and place instances.** Check joins, interference, bevels, texture scale and grain. After sample acceptance, instance a source collection at the proxy transforms. Recheck size and floor contact on each placement. Keep independent variants separate and save a new furnished version.
14. **Measure again.** Reopen the furnished file. Read evaluated world geometry. Identify the intended endpoints for each question, excluding props from working heights and including projecting hardware in clearances. Show endpoints, units, affected routes and differences from the proxy study.

## 6. Render and resume

15. **Build a view set.** Use an orthographic overview and eye-level interior views. Record camera transforms, projection, lens, framing, light sources and exposure. For an HDRI, record its source, strength and rotation. Produce numbered low-resolution previews, then render selected views. Track which views each change affects. Lock unchanged settings for comparisons.
16. **Test the handoff.** Save the editable scene, scripts, brief, source measurements, asset manifest and reproduction commands. Pack permitted assets and list remaining dependencies. Reopen in a clean process. In a disposable copy, change a single item, recheck adjacent clearances and compare the object transforms and views that should have stayed fixed. Report what actually passed and what still needs review.
