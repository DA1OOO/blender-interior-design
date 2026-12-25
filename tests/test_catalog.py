# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline catalog tests with synthetic glTF data."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import catalog


class TestCatalog(unittest.TestCase):
    def test_rank(self):
        items = {'a': {'name': 'Tall side table'}, 'b': {'name': 'Side table'}}
        self.assertEqual(catalog.search(items, 'side table', 1)[0]['id'], 'b')

    def test_reject_unknown_paths(self):
        for value in ('../outside', '/absolute', 'a\\b', 'https://example.org/b', '%2e%2e/file'):
            doc = json.dumps({'buffers': [{'uri': value}]})
            with self.assertRaises(ValueError):
                catalog.validate_gltf(doc, set())
        with self.assertRaises(ValueError):
            catalog.check_url('https://dl.polyhaven.org.example.org/path')
        with self.assertRaises(ValueError):
            catalog.validate_gltf('{"images":[{"uri":"absent.png"}]}', set())

    def test_acquire(self):
        model = b'{"buffers":[{"uri":"part.bin"}],"images":[{"uri":"textures/a.png"}]}'
        payloads = {'model': model, 'buffer': b'buffer', 'image': b'image'}

        def spec(key):
            data = payloads[key]
            return dict(size=len(data), md5=hashlib.md5(data, usedforsecurity=False).hexdigest(), url=key)

        entry = dict(spec('model'), include={'part.bin': spec('buffer'), 'textures/a.png': spec('image')})
        meta = {'gltf': {'1k': {'gltf': entry}}}
        with tempfile.TemporaryDirectory() as tmp, patch.object(catalog, 'metadata', return_value=meta), \
                patch.object(catalog, 'read', side_effect=lambda k, size: payloads[k]):
            dest = Path(tmp) / 'sample'
            catalog.fetch('model', '1k', dest)
            self.assertEqual((dest/'textures/a.png').read_bytes(), b'image')
            self.assertEqual((dest/'model.gltf').read_bytes(), model)
            self.assertEqual(len(json.loads((dest/'source.json').read_text())['files']), 3)
            with self.assertRaises(ValueError):
                catalog.fetch('model', '1k', dest)
            payloads['image'] = b'wrong'
            with self.assertRaises(ValueError):
                catalog.fetch('model', '1k', dest.parent/'broken')
            self.assertFalse((dest.parent/'broken').exists())
