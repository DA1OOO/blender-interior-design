# SPDX-License-Identifier: GPL-3.0-or-later
"""Search Poly Haven locally and fetch a selected glTF model with its dependencies."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = 'https://api.polyhaven.com/'
UA = 'blender-interior-design/1.0 (https://github.com/DA1OOO/blender-interior-design)'
LIMIT = 256 * 1024 * 1024


def check_url(url):
    u = urlsplit(url)
    if u.scheme != 'https' or u.netloc not in ('api.polyhaven.com', 'dl.polyhaven.org'):
        raise ValueError('Unexpected Poly Haven host')


class Redirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read(url, limit):
    check_url(url)
    with build_opener(Redirects()).open(Request(url, headers={'User-Agent': UA}), timeout=45) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Response exceeded expected size')
    return data


def metadata(endpoint):
    return json.loads(read(API + endpoint, 32 * 1024 * 1024))


def words(value):
    return set(re.findall(r'[a-z0-9]+', value.lower()))


def search(catalog, query, count):
    terms = words(query)
    if not terms:
        raise ValueError('Use English search terms')
    results = []
    for key, item in catalog.items():
        title = item.get('name', key)
        tags = (item.get('categories') or []) + (item.get('tags') or [])
        matches = terms & words(' '.join([title, key] + tags))
        if matches:
            results.append((len(matches), len(terms & words(title)), -len(words(title)), key, dict(
                id=key, name=title, matched=sorted(matches),
                source='https://polyhaven.com/a/' + key,
                files=API + 'files/' + key, creators=list(item.get('authors') or {}))))
    return [row[-1] for row in sorted(results, reverse=True)[:count]]


def safe_name(name):
    if not isinstance(name, str) or not all(re.fullmatch(r'[A-Za-z0-9_+-][A-Za-z0-9_.+ -]*', part)
                                            for part in name.split('/')):
        raise ValueError('Unexpected asset path')
    return name


def validate_gltf(data, available):
    doc = json.loads(data)
    for entry in doc.get('buffers', []) + doc.get('images', []):
        uri = entry.get('uri')
        if uri is not None and not uri.startswith('data:'):
            name = safe_name(unquote(uri))
            if name not in available:
                raise ValueError('Missing glTF dependency: ' + name)


def fetch(key, quality, dest):
    if not re.fullmatch('[A-Za-z0-9_-]+', key):
        raise ValueError('Invalid asset ID')
    if dest.exists() or dest.is_symlink():
        raise ValueError('Choose a new output directory')
    formats = metadata('files/' + key).get('gltf', {})
    spec = formats.get(quality, {}).get('gltf')
    if not spec:
        raise ValueError('Available glTF resolutions: ' + (', '.join(formats) or 'none'))
    files = dict(spec.get('include', {}))
    files['model.gltf'] = spec
    if len(files) > 200 or sum(f['size'] for f in files.values()) > LIMIT:
        raise ValueError('Choose a smaller model or resolution')
    manifest = dict(provider='Poly Haven', source='https://polyhaven.com/a/' + key,
                    license='CC0', terms='https://polyhaven.com/license', resolution=quality, files={})
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
        root = Path(scratch) / 'asset'
        for name, record in files.items():
            path = root / safe_name(name)
            if path.suffix.lower() not in ('.bin', '.jpg', '.jpeg', '.png', '.webp', '.gltf', '.ktx2'):
                raise ValueError('Unexpected dependency type: ' + name)
            size = record['size']
            if not 0 < size <= LIMIT:
                raise ValueError('Unexpected file size')
            data = read(record['url'], size)
            if len(data) != size or hashlib.md5(data, usedforsecurity=False).hexdigest() != record['md5']:
                raise ValueError('Transfer mismatch: ' + name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(data)
            manifest['files'][name] = dict(url=record['url'], bytes=size, sha256=hashlib.sha256(data).hexdigest())
        validate_gltf((root / 'model.gltf').read_bytes(), files)
        (root / 'source.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
        root.rename(dest)
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='action', required=True)
    s = sub.add_parser('search')
    s.add_argument('query')
    s.add_argument('--kind', choices=['models', 'textures', 'hdris'], default='models')
    s.add_argument('--limit', type=int, default=5)
    f = sub.add_parser('fetch')
    f.add_argument('id')
    f.add_argument('--resolution', default='1k')
    f.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.action == 'search':
        if a.limit < 1:
            p.error('Use a positive result limit')
        result = dict(provider='Poly Haven', results=search(metadata('assets?t=' + a.kind), a.query, a.limit))
    else:
        result = fetch(a.id, a.resolution, a.out)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError) as error:
        sys.exit('Catalog error: ' + str(error))
