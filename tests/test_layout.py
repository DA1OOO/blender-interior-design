# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic geometry only. Run with python3 -B -m unittest discover -s tests."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'layout.py'


class LayoutTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plan = dict(unit='cm', parts=[
            ['A&B', 'fixture', [0, 0, 0], [10, 10, 10], 'FFFFFF'],
            ['Shelf', 'furniture', [15, 0, 0], [10, 10, 10], '112233']],
            gaps=[['A&B', 'Shelf', 'x']],
            moves={'touch': {'Shelf': [-5, 0, 0]}, 'overlap': {'Shelf': [-6, 0, 0]},
                   'offset': {'Shelf': [0, 20, 0]}})

    def invoke(self, *args, raw=None, fail=False):
        src = self.root / 'plan.json'
        src.write_text(raw or json.dumps(self.plan, ensure_ascii=False), encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', str(SCRIPT), str(src), *args],
                           cwd=self.root, capture_output=True, encoding='utf-8')
        if fail:
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn('Traceback', r.stderr)
            return
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_geometry(self):
        res = self.invoke('--svg', 'views')
        self.assertEqual(res['base']['gaps'][0]['clear_mm'], 50)
        self.assertEqual(res['touch']['gaps'][0]['clear_mm'], 0)
        self.assertFalse(res['touch']['overlapping_boxes'])
        self.assertEqual(res['overlap']['gaps'][0]['overlap_mm'], 10)
        self.assertEqual(res['overlap']['overlapping_boxes'], [['A&B', 'Shelf']])
        self.assertIsNone(res['offset']['gaps'][0]['clear_mm'])
        for name in res:
            ET.parse(self.root / 'views' / (name + '.svg'))

    def test_units(self):
        for unit, expected in [('mm', 5), ('cm', 50), ('m', 5000)]:
            self.plan['unit'] = unit
            self.assertEqual(self.invoke()['base']['gaps'][0]['clear_mm'], expected)

    def test_invalid_input(self):
        self.invoke(raw='{"unit":"mm",' + json.dumps(self.plan)[1:], fail=True)
        for changes in [dict(move={}), dict(unit='ft'), dict(moves={'move': {'A&B': [1,0,0]}}),
                        dict(moves={'../outside': {}}), dict(parts=self.plan['parts'] * 2)]:
            self.invoke(raw=json.dumps(dict(self.plan, **changes)), fail=True)

    def test_preserve_existing_files(self):
        self.invoke('--svg', 'views')
        marker = self.root / 'views' / 'base.svg'
        marker.write_bytes(b'custom')
        self.invoke('--svg', 'views', fail=True)
        self.invoke('--svg', 'new', '--build', 'views', fail=True)
        self.assertFalse((self.root / 'new').exists())
        self.assertEqual(marker.read_bytes(), b'custom')
