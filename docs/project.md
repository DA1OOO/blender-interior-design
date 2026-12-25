# Field notes

These examples show what to ask Codex to inspect in a detailed project. The bundled layout tool handles axis-aligned boxes and translations. Curved furniture and rotating parts require additional modeling or custom scripts.

### Which width belongs in the model?

A dimension on a floor plan may run between wall centerlines. A tape measure in the same room runs between the inside faces. Check both endpoints before attributing any difference to wall thickness. For furniture placement, use the clear width at the relevant height.

> Trace the walls, openings and shafts. Leave the dimensions off the printable copy. Keep the original readings in a separate table. When I return the marked-up sheet, flag anything ambiguous before you update the model.

| Check openings in the empty shell | Add furniture from the same angle |
| :---: | :---: |
| ![Wall and floor geometry with the ceiling hidden](images/shell.png) | ![Furniture and main circulation paths in the apartment](images/layout.png) |

### What if the doorway moves?

![Two side walls and a lintel assembled around the same opening](images/opening.png)

Give the two wall sections and the lintel one shared opening position and width. When a site measurement changes, update that definition and check the opening again. Keep the original drawing and the field measurement separate until you know which surfaces each one refers to.

### Where does the table end?

![Orange bounds include the vase and leaves. Green bounds isolate the table.](images/table-bounds.png)

Ask for the height of a dining table and you might get the height of the tallest leaf in the vase. The orange box includes everything on the table. For tabletop height, measure from the finished floor to the top surface. For clearance behind a chair, include the parts that stick out, right down to the cabinet handles.

### What happens halfway through opening a door?

![Three views of a door swinging past an extended drawer](images/door-swing.png)

The door can clear an open drawer at both ends of its swing and still catch it halfway through. The three frames show where to look. To investigate, rotate the door and handle together about the hinge, sample the whole arc and check more closely around the smallest gap. A few snapshots can miss contact.

### Can you change one chair without moving the other three?

![An upholstered chair, a slat-back alternative and its individual components](images/chair-build.png)

The starting point on the left is [Dining Chair 02 from Poly Haven](https://polyhaven.com/a/dining_chair_02). The slat-back version has separate rails, slats, seat and cushion. In Blender, put those pieces in one collection and place an instance at each seat. Edit the source to lower every backrest. Move one instance to pull out one chair.

| Check the cushion against the slats | Inspect the curved rail and joints |
| :---: | :---: |
| ![Two cushion variants seen from above](images/cushions.png) | ![Wireframe view of the chair components](images/wireframe.png) |

Measure the aisle again after replacing a box with a detailed chair. The backrest can extend farther into the aisle than the rear legs.

