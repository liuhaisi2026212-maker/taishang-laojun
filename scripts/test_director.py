"""Offline, black-box checks for the per-workspace director CLI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'skills/taishang-laojun/scripts/director.py'
MARKER = '.laojun-workspace'
CARD = {
    'kind': 'choice', 'scope': '面向家长', 'text': '先说动作',
    'why': '不喜欢喊口号', 'until': '同行问参数时不套用',
}


class DirectorTests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.base = Path(sandbox.name).resolve()
        self.root = self.workspace('项目 甲')
        self.file = self.root / '.laojun-private/director.json'

    def workspace(self, name):
        root = self.base / name
        root.mkdir()
        (root / MARKER).touch()
        return root

    def cli(self, command, data=None, *, cwd=None, reject=False, **options):
        result = subprocess.run(
            [sys.executable, '-B', str(SCRIPT), command], cwd=cwd or self.root,
            input='' if data is None else json.dumps(data, ensure_ascii=False),
            capture_output=True, encoding='utf-8', timeout=10,
            env=dict(os.environ, PYTHONUTF8='1', HOME=str(self.base), USERPROFILE=str(self.base)),
            **options,
        )
        if reject:
            self.assertNotEqual(result.returncode, 0, (command, data, result.stdout))
        else:
            self.assertEqual(result.returncode, 0, (command, result.stderr))
        return result.stdout

    def apply(self, revision='empty', *, cwd=None, **changes):
        payload = {'consent': True, 'revision': revision, **changes}
        updated = json.loads(self.cli('apply', payload, cwd=cwd))['revision']
        self.assertNotEqual(updated, revision)
        return updated

    def check_state(self, revision, items, cwd=None):
        state = json.loads(self.cli('show', cwd=cwd))
        self.assertEqual(state['revision'], revision)
        self.assertEqual(state['items'], items)

    def test_show_does_not_create_files(self):
        self.check_state('empty', {})
        self.assertEqual(list(self.root.iterdir()), [self.root / MARKER])

    def test_all_kinds_survive_reopening(self):
        items = {key: dict(CARD, kind=kind) for key, kind in (
            ('说话', 'choice'), ('限制', 'boundary'), ('反馈', 'feedback'), ('试试', 'trial'))}
        rev = self.apply(put=items, drop=[])
        self.check_state(rev, items)

    def test_replace_and_forget_by_key(self):
        rev = self.apply(put={'说话': CARD, '开头': CARD})
        replacement = dict(CARD, text='先演示')
        rev = self.apply(rev, put={'说话': replacement})
        self.check_state(rev, {'说话': replacement, '开头': CARD})
        rev = self.apply(rev, drop=['开头'])
        self.check_state(rev, {'说话': replacement})

    def test_export_is_readable_and_read_only(self):
        rev = self.apply(put={'说话': CARD, '开头': dict(CARD, text='拍一遍')})
        before = self.file.read_bytes()
        output = self.cli('export')
        for phrase in ('说话', '开头', '拍一遍', CARD['scope'], CARD['text'],
                       CARD['why'], CARD['until']):
            self.assertIn(phrase, output)
        self.assertEqual(before, self.file.read_bytes())
        self.assertEqual(json.loads(self.cli('show'))['revision'], rev)

    def test_clear_removes_archive(self):
        rev = self.apply(put={'说话': CARD})
        self.assertTrue(self.file.is_file())
        after = json.loads(self.cli('clear', {'consent': True, 'revision': rev}))['revision']
        self.assertFalse(self.file.exists())
        self.assertNotEqual(after, 'empty')
        self.check_state(after, {})
        token = self.file.with_name('.generation')
        self.assertEqual(json.loads(token.read_text(encoding='utf-8')), {'revision': after})
        self.assertEqual({p for p in self.root.rglob('*') if p.is_file()},
                         {self.root / MARKER, token})

    def test_stale_first_save_cannot_resurrect_cleared_or_forgotten_entries(self):
        for operation in ('clear', 'apply'):
            folder = self.workspace(operation)
            first = {'consent': True, 'revision': 'empty', 'put': {'语气': CARD}}
            rev = json.loads(self.cli('apply', first, cwd=folder))['revision']
            data = {'consent': True, 'revision': rev}
            if operation == 'apply':
                data['drop'] = ['语气']
            new = json.loads(self.cli(operation, data, cwd=folder))['revision']
            self.cli('apply', first, cwd=folder, reject=True)
            self.check_state(new, {}, folder)
            self.apply(new, cwd=folder, put={'说话': CARD})

    def test_process_exit_during_replace_releases_lock_and_next_change_recovers(self):
        # Use a subprocess so a hard exit simulates an interrupted atomic write.
        rev = self.apply(put={'说话': CARD})
        fixture = """import runpy, os, sys
script = sys.argv[1]
sys.argv = [script, 'apply']
os.replace = lambda *args: os._exit(37)
runpy.run_path(script,run_name='__main__')
"""
        for action in ('apply', 'clear'):
            data = {'consent': True, 'revision': rev, 'put': {'取舍': dict(CARD, text='中断前')}}
            result = subprocess.run([sys.executable, '-B', '-c', fixture, str(SCRIPT)],
                                    cwd=self.root, input=json.dumps(data).encode(), timeout=10)
            self.assertEqual(result.returncode, 37)
            pending = self.file.with_name('.director.pending')
            self.assertTrue(pending.exists())
            self.check_state(rev, {'说话': CARD})
            if action == 'apply':
                rev = self.apply(rev, put={'说话': CARD})
                self.check_state(rev, {'说话': CARD})
            else:
                self.cli('clear', {'consent': True, 'revision': rev})
                self.assertFalse(self.file.exists())
            self.assertFalse(pending.exists())

    def test_private_generation_and_staging_symlinks_do_not_touch_outside_data(self):
        if os.name != 'posix':
            self.skipTest('Requires symlink support')
        rev = self.apply(put={'说话': CARD})
        outside = self.base / 'ordinary'
        outside.write_bytes(b'untouched')
        pending = self.file.with_name('.director.pending')
        pending.symlink_to(outside)
        self.cli('clear', {'consent': True, 'revision': rev}, reject=True)
        self.check_state(rev, {'说话': CARD})
        pending.unlink()
        self.cli('clear', {'consent': True, 'revision': rev})
        token = self.file.with_name('.generation')
        token.unlink()
        token.symlink_to(outside)
        self.cli('show', reject=True)
        self.assertEqual(outside.read_bytes(), b'untouched')

    def test_export_separates_long_lived_decisions_from_provisional_feedback(self):
        self.apply(put={'开场': CARD, '新反馈': dict(CARD, kind='feedback')})
        text = self.cli('export')
        habits, trials = text.split('【这次复盘】')
        self.assertIn('开场', habits)
        self.assertNotIn('新反馈', habits)
        self.assertIn('新反馈', trials)

    def test_workspace_isolation(self):
        other = self.workspace('项目 乙')
        rev = self.apply(put={'说话': CARD})
        self.check_state('empty', {}, other)
        second = dict(CARD, text='从提问开始')
        rev2 = self.apply(cwd=other, put={'说话': second})
        self.check_state(rev, {'说话': CARD})
        self.cli('clear', {'consent': True, 'revision': rev})
        self.check_state(rev2, {'说话': second}, other)

    def test_mutations_require_true_consent_and_current_revision(self):
        old = self.apply(put={'说话': CARD})
        rev = self.apply(old, put={'开头': CARD})
        for metadata in ({'consent': True}, {'revision': rev},
                         {'consent': True, 'revision': old},
                         *({'revision': rev, 'consent': v} for v in (False, 1, 'true'))):
            with self.subTest(metadata=metadata):
                self.cli('apply', dict(metadata, drop=['说话']), reject=True)
                self.cli('clear', metadata, reject=True)
        self.check_state(rev, {'说话': CARD, '开头': CARD})

    def test_invalid_cards_reject_entire_batch(self):
        rev = self.apply(put={'说话': CARD})
        invalid = {'unknown kind': dict(CARD, kind='other'), 'extra': dict(CARD, extra='未知字段')}
        for key in CARD:
            invalid[f'missing {key}'] = {k: v for k, v in CARD.items() if k != key}
            for issue, value in (('blank', '  '), ('number', 1), ('long', '长' * 4096)):
                invalid[f'{issue} {key}'] = {**CARD, key: value}
        for case, card in invalid.items():
            with self.subTest(case=case):
                self.cli('apply', {'consent': True, 'revision': rev, 'drop': ['说话'],
                                   'put': {'开头': CARD, '坏项': card}}, reject=True)
        self.check_state(rev, {'说话': CARD})

    def test_unknown_request_fields(self):
        rev = self.apply(put={'说话': CARD})
        data = {'consent': True, 'revision': rev, 'extra': '未知字段'}
        self.cli('apply', dict(data, drop=['说话']), reject=True)
        self.cli('clear', data, reject=True)
        self.check_state(rev, {'说话': CARD})

    @unittest.skipUnless(os.name == 'posix', 'Requires a per-process file size limit')
    def test_failed_write_preserves_previous_archive(self):
        import resource

        def forbid_file_writes():
            resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))

        rev = self.apply(put={'说话': CARD})
        before = self.file.read_bytes()
        self.cli('apply', {'consent': True, 'revision': rev, 'put': {'开头': CARD}},
                 reject=True, preexec_fn=forbid_file_writes)
        self.assertEqual(self.file.read_bytes(), before)
        self.check_state(rev, {'说话': CARD})
        recovered = self.apply(rev, put={'开头': CARD})
        self.check_state(recovered, {'说话': CARD, '开头': CARD})

    def assert_blocked(self, rev):
        # Use a real, current revision so a stale-write error cannot mask an unsafe path.
        data = {'consent': True, 'revision': rev}
        for command, payload in (('show', None), ('export', None),
                                 ('apply', dict(data, put={'开头': CARD})), ('clear', data)):
            with self.subTest(command=command):
                output = self.cli(command, payload, reject=True)
                self.assertNotIn(CARD['text'], output)

    def test_missing_or_invalid_workspace_marker(self):
        marker = self.root / MARKER
        marker.unlink()
        self.assert_blocked('empty')
        self.assertFalse(self.file.exists())
        marker.touch()
        rev = self.apply(put={'说话': CARD})
        marker.unlink()
        self.assert_blocked(rev)
        marker.write_bytes(b'not empty')
        self.assert_blocked(rev)
        marker.unlink()
        marker.mkdir()
        self.assert_blocked(rev)

    def test_git_root_and_ancestor(self):
        rev = self.apply(put={'说话': CARD})
        git = self.root / '.git'
        git.mkdir()
        self.assert_blocked(rev)
        git.rmdir()
        (self.base / '.git').mkdir()
        self.assert_blocked(rev)
        (self.base / '.git').rmdir()
        (self.base / '.git').touch()
        self.assert_blocked(rev)

    def replace_with_link(self, source):
        target = source.rename(self.base / source.name)
        try:
            source.symlink_to(target, target_is_directory=target.is_dir())
        except OSError as error:
            self.skipTest(f'Symbolic links unavailable: {error}')

    def test_workspace_marker_symlink(self):
        rev = self.apply(put={'说话': CARD})
        self.replace_with_link(self.root / MARKER)
        self.assert_blocked(rev)

    def test_private_directory_symlink(self):
        rev = self.apply(put={'说话': CARD})
        before = self.file.read_bytes()
        self.replace_with_link(self.file.parent)
        self.assert_blocked(rev)
        self.assertEqual(self.file.read_bytes(), before)

    def test_archive_symlink(self):
        rev = self.apply(put={'说话': CARD})
        before = self.file.read_bytes()
        self.replace_with_link(self.file)
        self.assert_blocked(rev)
        self.assertTrue(self.file.is_symlink())
        self.assertEqual(self.file.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
