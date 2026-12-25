#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect or render a Blender shot without changing its .blend. Python 3.9+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for buf in iter(lambda: f.read(1024 * 1024), b''):
            h.update(buf)
    return h.hexdigest()


def frames(spec):
    # Inclusive, native Blender frame numbers. Encode only contiguous runs.
    selected = set()
    for token in spec.split(','):
        match = re.fullmatch(r'(\d+)(?:-(\d+))?', token.strip())
        if not match:
            raise ValueError("Use 1,7,16-24 (nonnegative native frame numbers)")
        lo, hi = int(match[1]), int(match[2] or match[1])
        if hi < lo or hi > 1048574:
            raise ValueError("Unordered or out-of-bounds frame range")
        selected.update(range(lo, hi + 1))
    return sorted(selected)


def locate(value=None):
    requested = value or os.getenv("BLENDER")
    candidates = [requested] if requested else ["blender", "/Applications/Blender.app", "~/Applications/Blender.app"]
    for item in candidates:
        name = os.path.expanduser(item)
        if name.endswith(".app"):
            name += "/Contents/MacOS/Blender"
        path = shutil.which(name)
        if path:
            return str(Path(path).resolve())
    raise ValueError("Set BLENDER to the trusted Blender executable or use --blender PATH")


def cli():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--blender', help="executable, overrides BLENDER")
    sub = ap.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('doctor', help="report installed tools, CPU and space")
    d.add_argument('--disk', default='.')
    for name in ('inspect', 'render'):
        p = sub.add_parser(name)
        p.add_argument('blend', type=Path)
        p.add_argument('--scene')
        p.add_argument('--threads', type=int, default=0, help='0 uses Blender auto')
        if name == 'inspect':
            continue
        p.add_argument('--out', type=Path, required=True, help="new take directory")
        p.add_argument('--frames', required=True, type=frames, help='1,7,16-24 (inclusive)')
        p.add_argument('--camera')
        p.add_argument('--scale', type=int, help="absolute Blender resolution percentage (1–100)")
        p.add_argument('--engine', choices=('cycles', 'eevee'))
        p.add_argument('--samples', type=int)
        p.add_argument('--format', choices=('png','png16','exr'), default='png')
        p.add_argument('--alpha', action='store_true', help="request transparent film and RGBA")
        p.add_argument('--depends', action='append', default=[], type=Path, help='extra dependency file, repeatable')
        p.add_argument('--revision', default='', help='explicit external bake/sequence revision')
        p.add_argument('--resume', action='store_true', help='verify existing hashes and render missing frames')
    a = ap.parse_args()
    if a.cmd == 'doctor':
        tools = {}
        for name in ('blender', 'ffmpeg', 'ffprobe'):
            try:
                exe = locate(a.blender) if name == 'blender' else shutil.which(name)
                if not exe:
                    raise ValueError('not on PATH')
                v = subprocess.check_output([exe, '--version' if name=='blender' else '-version'],
                                            stderr=subprocess.DEVNULL, text=True, timeout=25)
                tools[name] = [exe, v.splitlines()[0]]
            except (OSError, ValueError, subprocess.SubprocessError) as err:
                tools[name] = str(err)
        print(json.dumps(dict(tools=tools, python=sys.version.split()[0], cpus=os.cpu_count(),
                              free_GiB=round(shutil.disk_usage(a.disk).free/2**30, 2)), indent=2))
        return
    source = a.blend.resolve(strict=True)
    if source.suffix.lower() != '.blend' or not source.is_file():
        ap.error('provide a .blend file')
    if not 0 <= a.threads <= 1024:
        ap.error('invalid thread count')
    a.blend = source
    if a.cmd == 'render':
        if a.scale is not None and not 1 <= a.scale <= 100:
            ap.error('use a scale from 1 to 100')
        if a.samples is not None and a.samples < 1:
            ap.error('samples must be positive')
        a.depends = [f.resolve(strict=True) for f in a.depends]
        if not all(f.is_file() for f in a.depends):
            ap.error('use individual files for --depends')
        a.out = a.out.resolve()
        groups = []
        for n in a.frames:
            if groups and n == groups[-1][1]+1:
                groups[-1][1]=n
            else:
                groups.append([n,n])
        a.frames=','.join(f'{start}-{end}' for start,end in groups)
    cmd = [locate(a.blender), '-b', '--factory-startup', '--disable-autoexec', str(source),
           '-t', str(a.threads), '--python-exit-code', '1', '-P', str(Path(__file__).resolve()),
           '--', 'studio-worker', json.dumps(vars(a), default=str)]
    # Keep Blender's progress on stderr. Only the worker result goes to stdout.
    result = None
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, errors='replace') as proc:
        for line in proc.stdout:
            if line.startswith('STUDIO_JSON '):
                result = line[12:]
            else:
                print(line, file=sys.stderr, end='')
        if proc.wait() != 0 or not result:
            raise RuntimeError("Blender did not finish. See stderr and take.json for progress.")
    print(json.dumps(json.loads(result), ensure_ascii=False, indent=2))


@contextmanager
def exclusive(folder, resume):
    folder.mkdir(parents=True, exist_ok=resume)
    lock = folder / '.render.lock'
    try:
        lock.mkdir()
    except FileExistsError:
        raise RuntimeError('Take locked. Check for another render or use a new directory.')
    try:
        yield
    finally:
        lock.rmdir()


def commit(path, data):
    tmp = path.with_suffix('.tmp')
    with tmp.open('x', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    tmp.replace(path)


def worker(a):
    import bpy
    if a.cmd == "render":
        a.frames=frames(a.frames)
    if Path(bpy.data.filepath).resolve() != Path(a.blend):
        raise ValueError('Scene was not loaded')
    sc = bpy.data.scenes[a.scene] if a.scene else bpy.context.scene
    r = sc.render
    deps = set()
    missing = set()
    for name in bpy.utils.blend_paths(absolute=True, packed=False):
        if not name:
            continue
        p = Path(name)
        if p.is_file():
            deps.add(str(p.resolve()))
        else:
            missing.add(name)
    stacks = [s.node_tree for s in bpy.data.scenes if s.use_nodes and s.node_tree] + list(bpy.data.node_groups)
    outputs = [n for tree in stacks for n in tree.nodes if n.type == 'OUTPUT_FILE' and not n.mute]
    sources = [im.name for im in bpy.data.images if im.source in {'SEQUENCE', 'TILED'}]
    editor = sc.sequence_editor
    strips = (getattr(editor, 'strips', None) or getattr(editor, 'sequences', None) or [])
    if a.cmd == 'render':
        if outputs:
            raise ValueError('Active compositor File Output nodes may write outside the take. Redirect in a project copy or mute them before using this runner.')
        if r.use_multiview:
            raise ValueError('Multi-view requires a project-specific render script')
        if a.camera:
            cam = sc.objects[a.camera]
            if cam.type != 'CAMERA':
                raise ValueError('not a camera')
            sc.camera = cam
        if a.scale is not None:
            r.resolution_percentage = a.scale
        if a.engine:
            if a.engine == 'cycles':
                r.engine = 'CYCLES'
            else:
                try:
                    r.engine = 'BLENDER_EEVEE_NEXT'
                except TypeError:
                    r.engine = 'BLENDER_EEVEE'
        if a.samples is not None:
            if r.engine == 'CYCLES':
                sc.cycles.samples = a.samples
            elif r.engine.startswith('BLENDER_EEVEE') and hasattr(getattr(sc, 'eevee', None),'taa_render_samples'):
                sc.eevee.taa_render_samples = a.samples
            else:
                raise ValueError("samples override not supported by this engine/version")
        if a.alpha:
            r.film_transparent = True
    samples = sc.cycles.samples if r.engine == 'CYCLES' else getattr(getattr(sc, 'eevee', None),'taa_render_samples',None)
    info = dict(blender=bpy.app.version_string, build=bpy.app.build_hash.decode(errors='replace'), scene=sc.name,
                engine=r.engine, samples=samples, fps=r.fps/r.fps_base, frame_range=[sc.frame_start, sc.frame_end],
                camera=sc.camera.name if sc.camera else None, cameras=[o.name for o in sc.objects if o.type=='CAMERA'],
                canvas=[r.resolution_x, r.resolution_y], scale=r.resolution_percentage,
                nominal_px=[int(n*r.resolution_percentage/100) for n in (r.resolution_x,r.resolution_y)],
                pixel_aspect=[r.pixel_aspect_x,r.pixel_aspect_y], border=r.use_border,
                transparent=r.film_transparent, view=sc.view_settings.view_transform, look=sc.view_settings.look,
                display=sc.display_settings.display_device, exposure=sc.view_settings.exposure,
                objects=len(sc.objects), sequencer_strips=len(strips), active_file_outputs=[n.name for n in outputs], external_files=sorted(deps),
                missing_or_patterns=sorted(missing), tiled_or_sequence=sources,
                marker_cameras=[(m.frame,m.camera.name) for m in sc.timeline_markers if m.camera])
    if a.cmd == 'inspect':
        return info
    if not sc.camera:
        raise ValueError('Set a camera or use a custom compositor/VSE workflow')
    if r.use_border or (len(strips) and r.use_sequencer):
        raise ValueError('This runner expects whole camera frames. Check render border and VSE in a working copy.')
    if a.camera and info['marker_cameras']:
        raise ValueError("Camera cuts on markers conflict with --camera")
    if (missing or sources) and a.resume and not a.revision:
        raise ValueError('Untracked external assets. Review inspect, supply --revision from the first run or use a fresh take.')
    if a.frames[0] < sc.frame_start or a.frames[-1] > sc.frame_end:
        raise ValueError('Outside scene frame range. Verify 0-based timeline vs Blender frame numbers.')
    deps.update(a.depends)
    info['format'] = a.format
    identity = dict(scene_hash=sha(a.blend), source=str(a.blend), runner=sha(__file__),
                    dependencies={k:sha(k) for k in sorted(deps)}, revision=a.revision, render=info)
    # Normalize tuples such as camera markers for a stable JSON comparison.
    identity = json.loads(json.dumps(identity))
    out = Path(a.out)
    meta = out/'take.json'
    ext = 'exr' if a.format == 'exr' else 'png'
    r.image_settings.file_format = 'OPEN_EXR' if ext=='exr' else 'PNG'
    r.image_settings.color_mode = 'RGBA' if r.film_transparent else 'RGB'
    r.image_settings.color_depth = '8' if a.format=='png' else '16'
    r.use_file_extension = True
    r.use_overwrite = True
    r.use_placeholder = False
    if ext=='png':
        r.image_settings.compression=20
    rendered = []
    hits = []
    start = time.monotonic()
    with exclusive(out, a.resume):
        if a.resume and meta.exists():
            data=json.loads(meta.read_text(encoding='utf8'))
            if data['identity'] != identity:
                raise ValueError('Scene, dependencies, settings or revision changed. Use a new take.')
        else:
            if any(p.name!='.render.lock' for p in out.iterdir()):
                raise ValueError('Unrecognized or non-empty output directory')
            data = dict(identity=identity, frames={})
            commit(meta, data)
        for num in a.frames:
            name = 'frame_%06d.%s' % (num,ext)
            path = out/name
            rec = data['frames'].get(str(num))
            if path.exists():
                if not rec or rec['sha256'] != sha(path):
                    raise ValueError(f'Untracked/modified frame {name}, preserve it and use a new take')
                hits.append(num)
                continue
            sc.frame_set(num)
            before = time.monotonic()
            import tempfile
            with tempfile.TemporaryDirectory(dir=out) as scratch:
                tmp=Path(scratch)/name
                r.filepath=str(tmp)
                status=bpy.ops.render.render(scene=sc.name,write_still=True)
                if 'FINISHED' not in status or not tmp.is_file() or not tmp.stat().st_size:
                    raise RuntimeError(f'Failed to produce frame {num}')
                tmp.rename(path)
            data['frames'][str(num)] = dict(file=name, sha256=sha(path), bytes=path.stat().st_size,
                                             seconds=round(time.monotonic()-before,4),camera=sc.camera.name)
            commit(meta, data)
            rendered.append(num)
    return dict(take=str(meta),rendered=rendered,verified_hits=hits,seconds_in_worker=round(time.monotonic()-start,4))


if __name__ == '__main__':
    if '--' in sys.argv and sys.argv[sys.argv.index('--')+1:][:1] == ['studio-worker']:
        result=worker(argparse.Namespace(**json.loads(sys.argv[-1])))
        print('STUDIO_JSON '+json.dumps(result),flush=True)
    else:
        try:
            cli()
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as e:
            sys.exit(str(e))

