"""Offline checks for the optional single-entry distribution."""
import shutil
import tempfile
import unittest
from pathlib import Path

from build_single import LINK, NAME, build
from build_views import ORDER, REFERENCES, ROOT


class SingleSkill(unittest.TestCase):
    def setUp(self):
        self.sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(self.sandbox.cleanup)
        self.path = Path(self.sandbox.name).resolve()

    def test_one_skill_and_relative_routes(self):
        bundle = build(self.path / '含 空格')
        self.assertEqual(list(bundle.rglob('SKILL.md')), [bundle / 'SKILL.md'])
        entry = (bundle / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('name: ' + NAME + '\n', entry)
        for module in ORDER[1:]:
            self.assertIn('](references/' + module + '.md)', entry)
            child = (bundle / 'references' / (module + '.md')).read_text(encoding='utf-8')
            self.assertFalse(child.startswith('---'))
            self.assertIn('](../SKILL.md)', child)
            self.assertIn('](core-mind.md)', child)
        for f in bundle.rglob('*.md'):
            for _, target, _ in LINK.findall(f.read_text(encoding='utf-8')):
                if target.startswith(('#', 'http://', 'https://', 'mailto:')):
                    continue
                self.assertFalse(Path(target).is_absolute())
                linked = (f.parent / target.split('#')[0]).resolve()
                self.assertIn(bundle, linked.parents)
                self.assertTrue(linked.is_file(), linked)

    def test_only_public_files_and_unchanged_core(self):
        source = ROOT / 'skills' / ORDER[0]
        bundle = build(self.path)
        unchanged = ['references/LICENSE', 'references/THIRD-PARTY-NOTICES.md',
                     'scripts/director.py', 'scripts/ai_tell_linter.py', 'scripts/compliance_linter.py',
                     'references/core-mind.md']
        for name in unchanged:
            self.assertEqual((source / name).read_bytes(), (bundle / name).read_bytes())
        expected = {'SKILL.md', *unchanged}
        expected.update('references/' + n + '.md' for n in REFERENCES + ORDER[1:])
        self.assertEqual({p.relative_to(bundle).as_posix() for p in bundle.rglob('*')
                          if p.is_file()}, expected)

    def test_no_install_or_replace(self):
        with self.assertRaises(ValueError):
            build(ROOT / 'skills')
        dest = build(self.path)
        marker = dest / 'example'
        marker.write_bytes(b'unchanged')
        with self.assertRaises(FileExistsError):
            build(self.path)
        self.assertEqual(marker.read_bytes(), b'unchanged')

    def test_bad_link_and_missing_file_fail_without_partial_output(self):
        root = self.path / 'copy'
        shutil.copytree(ROOT / 'skills', root / 'skills')
        entry = root / 'skills' / ORDER[0] / 'SKILL.md'
        with entry.open('a', encoding='utf-8') as f:
            f.write('\n[Missing](../../private.md)\n')
        with self.assertRaises(ValueError):
            build(self.path, root)
        self.assertFalse((self.path / NAME).exists())
        (root / 'skills' / ORDER[1] / 'SKILL.md').unlink()
        with self.assertRaises(FileNotFoundError):
            build(self.path, root)
        self.assertFalse((self.path / NAME).exists())


if __name__ == '__main__':
    unittest.main()
