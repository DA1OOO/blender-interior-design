# SPDX-License-Identifier: GPL-3.0-or-later
"""Check rectangular blocking studies; optionally build and reopen editable Blender files."""
import argparse
import itertools
import json
import math
from pathlib import Path
import re
import subprocess
import sys

FACTORS = {'mm': 1, 'cm': 10, 'm': 1000}
KINDS = ('floor', 'wall', 'fixture', 'furniture')

def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def read_plan(src):
    plan = json.loads(Path(src).read_text(encoding='utf-8-sig'), object_pairs_hook=unique_keys)
    if not isinstance(plan, dict) or plan.get('unit') not in FACTORS:
        raise ValueError('Set unit to mm, cm or m')
    extra = plan.keys() - {'unit', 'parts', 'moves', 'gaps'}
    if extra:
        raise ValueError(f'Unknown fields: {sorted(extra)}')
    if not isinstance(plan.get('parts'), list) or not isinstance(plan.get('gaps', []), list):
        raise ValueError('Expected parts and optional gaps as arrays')
    if not isinstance(plan.get('moves', {}), dict):
        raise ValueError('Expected moves as an object')
    return plan


def scenes(plan):
    factor = FACTORS[plan['unit']]
    def vector(v):
        if not isinstance(v, list) or len(v) != 3 or not all(type(x) in (int,float) and math.isfinite(x) for x in v):
            raise ValueError('Expected three finite numbers')
        values = [round(x*factor, 6) for x in v]
        if not all(math.isfinite(x) for x in values):
            raise ValueError('Non-finite dimension after unit conversion')
        return values
    base = {}
    for name, kind, start, size, color in plan['parts']:
        if not isinstance(name, str) or not name.strip() or not name.isprintable() or len(name.encode())>60 or name in base or kind not in KINDS:
            raise ValueError(f'Invalid name, duplicate or unknown kind: {name}')
        size = vector(size)
        if min(size)<=0 or not re.fullmatch('[a-fA-F0-9]{6}', color):
            raise ValueError(f'Invalid size or RGB: {name}')
        base[name] = (kind, vector(start), size, color)
    if not base:
        raise ValueError('Empty plan')
    yield 'base', base
    for label, moves in plan.get('moves', {}).items():
        if label.lower() == 'base' or not re.fullmatch('[a-z0-9_-]+', label):
            raise ValueError('Use a lowercase scenario ID other than base')
        if not isinstance(moves, dict):
            raise ValueError('Expected a mapping from object names to offsets')
        state = base.copy()
        for name, offset in moves.items():
            kind, start, size, color = base[name]
            if kind != 'furniture':
                raise ValueError('Use a separate plan for changes to fixed geometry')
            state[name] = (kind, [a+b for a,b in zip(start,vector(offset))],size,color)
        yield label,state

def spans(a,b):
    # Positive when separated, negative for shared extent, zero at contact.
    return [round(max(x,y)-min(x+w,y+d),6) for x,w,y,d in zip(a[1],a[2],b[1],b[2])]

def report(plan, parts):
    collisions = []
    for a,b in itertools.combinations(parts,2):
        if max(spans(parts[a],parts[b])) < 0:
            collisions.append([a,b])
    gaps = []
    for a,b,axis in plan.get('gaps',[]):
        if a==b or axis not in ('x','y','z'):
            raise ValueError('Expected two distinct objects and one axis')
        i = 'xyz'.index(axis)
        distances = spans(parts[a],parts[b])
        aligned = all(d<0 for j,d in enumerate(distances) if j!=i)
        gaps.append(dict(pair=[a,b],axis=axis,clear_mm=max(0,distances[i]) if aligned else None,
                         overlap_mm=max(0,-distances[i]) if aligned else None))
    return dict(overlapping_boxes=collisions,gaps=gaps)

def blender_worker(mode, src, label, dest):
    import bpy
    from mathutils import Vector
    parts = dict(scenes(read_plan(src)))[label]
    if mode=='build':
        if bpy.data.filepath or Path(dest).exists():
            raise ValueError('Build only into a new file from a blank startup')
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        sys.dont_write_bytecode=True
        import kit
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=kit.stage(1200,1200,samples=8)
        s.unit_settings.system='METRIC'
        mats={}
        for name,(kind,start,size,color) in parts.items():
            if color not in mats:
                mats[color]=kit.surface(color,color,rough=.72)
            obj=kit.box(name,[(x+w/2)/1000 for x,w in zip(start,size)],
                        [w/1000 for w in size],mats[color])
            obj['role']=kind
        # Same framing across scenarios. Compute extents from all states.
        all_parts=[v for _,state in scenes(read_plan(src)) for v in state.values()]
        bounds=[(min(v[1][i] for v in all_parts)/1000,max(v[1][i]+v[2][i] for v in all_parts)/1000) for i in range(3)]
        x,y,z=[(a+b)/2 for a,b in bounds]
        extent=max(b-a for a,b in bounds)
        camera=kit.camera((x,y,z+extent*2),(x,y,z),ortho=extent*1.12)
        camera.rotation_euler=(0,0,0)
        camera.data.clip_end=extent*5
        camera.data.clip_start=.001
        kit.panel('Softbox',(x,y,z+extent),(x,y,z),(extent,extent),extent**2*55)
        world=bpy.data.worlds.new('Ambient')
        world.use_nodes=True
        world.node_tree.nodes.get('Background').inputs[0].default_value=(.76,.78,.8,1)
        s.world=world
        bpy.ops.wm.save_as_mainfile(filepath=dest)
    else:
        if Path(bpy.data.filepath).resolve()!=Path(dest).resolve():
            raise ValueError('Unexpected Blender file')
        actual={}
        for name,(kind,start,size,color) in parts.items():
            obj=bpy.data.objects[name]
            corners=[obj.matrix_world @ Vector(p) for p in obj.bound_box]
            low=[min(p[i] for p in corners)*1000 for i in range(3)]
            dims=[max(p[i] for p in corners)*1000-low[i] for i in range(3)]
            err=max(abs(a-b) for a,b in zip(start+size,low+dims))
            if err>.1:
                raise ValueError(f'{name}: {err:.4f} mm discrepancy')
            actual[name]=dict(start_mm=low,size_mm=dims,max_error_mm=err)
        Path(dest).with_suffix('.verified.json').write_text(json.dumps(actual,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('--build',type=Path,help='new output directory')
    p.add_argument('--blender')
    p.add_argument('--svg',type=Path,help='write plan views to a new directory')
    p.add_argument('--cut-mm',type=float,default=1100,help='absolute wall section height in mm')
    a=p.parse_args()
    src=a.plan.resolve()
    plan=read_plan(src)
    states=dict(scenes(plan))
    result={k:report(plan,v) for k,v in states.items()}
    if a.svg and a.build and a.svg.resolve() == a.build.resolve():
        p.error('Use separate output directories for SVG and Blender')
    for folder in (a.svg, a.build):
        if folder and (folder.exists() or folder.is_symlink()):
            p.error(f'Choose a new output directory: {folder}')
    if a.build:
        from studio import locate
        exe = locate(a.blender)
    if a.svg:
        from plan_svg import draw
        if not math.isfinite(a.cut_mm):
            p.error('Invalid section height')
        draw(a.svg,states,result,a.cut_mm)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if not a.build:
        return
    out=a.build.resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out/'report.json').write_text(json.dumps(result,indent=2))
    snapshot=out/'plan.json'
    snapshot.write_text(json.dumps(plan,ensure_ascii=False,indent=2), encoding='utf-8')
    for label in result:
        dest=out/(label+'.blend')
        for mode in ('build','verify'):
            args=[exe,'-b','--factory-startup','-Y']
            if mode=='verify':
                args.append(str(dest))
            args+=['--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',mode,str(snapshot),label,str(dest)]
            with (out/(label+'.log')).open('a') as log:
                subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,check=True)
            if not (dest if mode=='build' else dest.with_suffix('.verified.json')).is_file():
                raise RuntimeError('Missing Blender output')

if __name__=='__main__':
    if '--' in sys.argv and 'bpy' in sys.modules:
        blender_worker(*sys.argv[sys.argv.index('--')+1:])
    else:
        try:
            main()
        except KeyError as e:
            sys.exit(f'Missing field or unknown part: {e}')
        except (OSError, TypeError, ValueError, OverflowError, subprocess.SubprocessError, RuntimeError) as e:
            sys.exit(f'Layout error: {e}')
