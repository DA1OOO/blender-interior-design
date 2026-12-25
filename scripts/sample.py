# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect a trusted local glTF in a fresh Blender process and render two previews."""
import argparse
import json
from pathlib import Path
import sys


def main():
    import bpy
    from mathutils import Vector
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', type=Path)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--space-mm', type=float, nargs=3, metavar=('X', 'Y', 'Z'))
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    if bpy.data.filepath or not bpy.app.background:
        p.error('Run in a new background process without a project file')
    src = args.model.resolve(strict=True)
    if src.suffix.lower() not in ('.gltf', '.glb'):
        p.error('Provide a trusted .gltf or .glb file')
    if args.space_mm and any(not 0 < n < float('inf') for n in args.space_mm):
        p.error('Use positive finite space dimensions')
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import kit
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = kit.stage(720, 720, samples=8)
    scene.unit_settings.system = 'METRIC'
    if 'FINISHED' not in bpy.ops.import_scene.gltf(filepath=str(src)):
        raise RuntimeError('Import failed')
    objects = list(scene.objects)
    if any(o.type in ('LIGHT', 'CAMERA') for o in objects):
        raise ValueError('Review the cameras or lights in the source before previewing')
    meshes = [o for o in objects if o.type == 'MESH']
    if not meshes:
        raise ValueError('No mesh objects')
    missing = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.size[0]]
    if missing:
        raise ValueError('Missing images: ' + str(missing))

    def bounds():
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        low = [float('inf')] * 3
        high = [-float('inf')] * 3
        for inst in deps.object_instances:
            if inst.object.type != 'MESH':
                continue
            matrix = inst.matrix_world
            for v in inst.object.data.vertices:
                for i, x in enumerate(matrix @ v.co):
                    low[i] = min(low[i], x)
                    high[i] = max(high[i], x)
        return Vector(low), Vector(high)

    lo, hi = bounds()
    before = lo.z * 1000
    for obj in objects:
        if not obj.parent:
            obj.location.z -= lo.z
    lo, hi = bounds()
    size = hi - lo
    if min(size) <= 0 or abs(lo.z) > .0001:
        raise ValueError('Check scale, geometry and ground contact')
    report = dict(axes='world XYZ at import orientation', size_mm=[round(x*1000, 3) for x in size],
                  original_min_z_mm=before, grounded_min_z_mm=lo.z*1000,
                  meshes=[dict(name=o.name, parent=o.parent.name if o.parent else None,
                               materials=[slot.name for slot in o.material_slots]) for o in meshes],
                  images=[i.name for i in bpy.data.images if i.source == 'FILE'])
    if args.space_mm:
        report['space_mm'] = args.space_mm
        report['excess_mm'] = [round(max(0, n-limit), 3) for n, limit in zip(report['size_mm'], args.space_mm)]
    center = (lo+hi) / 2
    d = size.length
    camera = kit.camera(center+Vector((1.5, -2, 1.2))*d, center, ortho=d*1.12)
    camera.data.clip_start = d*.001
    camera.data.clip_end = d*10
    kit.panel('Key', center+Vector((1, -1, 2))*d, center, (2*d, 2*d), 160*d*d)
    scene.world = bpy.data.worlds.new('Preview')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value = (.68,.68,.68,1)
    scene.render.image_settings.file_format = 'PNG'
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'sample.blend'))
    for view in ('material', 'clay'):
        if view == 'clay':
            bpy.context.view_layer.material_override = kit.surface('Clay', 'BDBDBD', rough=.8)
        scene.render.filepath = str(out/(view+'.png'))
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Preview failed')
    (out/'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
