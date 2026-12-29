"""Check personal workspaces and the clean export path without touching real data."""
from pathlib import Path
import tempfile
import os
from unittest.mock import patch
import unittest
import zipfile

from build_director import archive, create, NAME
from build_views import ROOT, render


class Workspaces(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def test_workspace_uses_one_local_entry(self):
        studio = create(self.root / '我的 编导')
        skill = studio / '.agents' / 'skills' / NAME
        self.assertEqual(list(studio.rglob('SKILL.md')), [skill / 'SKILL.md'])
        self.assertTrue((skill / 'scripts/director.py').is_file())
        self.assertIn('director.py show', (studio / 'AGENTS.md').read_text(encoding='utf-8'))
        self.assertEqual((studio / '.laojun-workspace').read_bytes(), b'')
        self.assertFalse((studio / '.laojun-private').exists())
        guide = (studio / '使用前先读.md').read_text(encoding='utf-8')
        for term in ('未加密', '所用模型', '备份', '不要整包'):
            self.assertIn(term, guide)

    def test_fresh_export_cannot_pick_up_live_profile(self):
        live = create(self.root / 'live')
        private = live / '.laojun-private'
        private.mkdir()
        secret = b'not-for-export-creator-instance'
        (private / 'director.json').write_bytes(secret)
        target = archive(self.root / 'new.zip')
        with zipfile.ZipFile(target) as z:
            self.assertIsNone(z.testzip())
            names = z.namelist()
            self.assertEqual(len(names), len(set(names)))
            self.assertEqual(sum(n.endswith('/SKILL.md') for n in names), 1)
            self.assertTrue(any(n.endswith('/.laojun-workspace') for n in names))
            for n in names:
                self.assertNotIn('.laojun-private/', n)
                self.assertNotIn(secret, z.read(n))
        with self.assertRaises(FileExistsError):
            archive(target)
        with self.assertRaises(FileExistsError):
            create(live)
        self.assertEqual((private / 'director.json').read_bytes(), secret)

    def test_archive_from_relative_path_and_failed_rebuild(self):
        nested = self.root / 'inside'
        nested.mkdir()
        old = Path.cwd()
        try:
            os.chdir(nested)
            file = archive('../test.zip')
            with zipfile.ZipFile(file) as z:
                self.assertIsNone(z.testzip())
                self.assertGreater(len(z.namelist()), 20)
            with patch.object(zipfile.ZipFile, 'write', side_effect=OSError):
                with self.assertRaises(OSError):
                    archive('../retry.zip')
            self.assertFalse(Path('../retry.zip').exists())
            archive('../retry.zip')
        finally:
            os.chdir(old)

    def test_reject_source_or_git_workspaces(self):
        with self.assertRaises(ValueError):
            create(ROOT / 'never-create-this')
        (self.root / '.git').mkdir()
        with self.assertRaises(ValueError):
            create(self.root / 'nested' / 'work')

    def test_continuation_is_in_both_bot_views(self):
        for lite in (False, True):
            text = render(bot=True, lite=lite)
            for phrase in ['不升级为长期规矩', '换题后先试', '反馈回来时允许推翻自己',
                           '换对话可由本人贴回', '不替本人换目标']:
                self.assertIn(phrase, text, msg=phrase)


if __name__ == '__main__':
    unittest.main()
