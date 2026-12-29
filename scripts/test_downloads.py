"""Verify what visitors can actually download, with no online services required."""
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import re
import tempfile
import unittest
import zipfile

import downloads
import build_views
from build_director import NAME, SKILL_ZIP

ROOT = build_views.ROOT


class Home(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.actions = []

    def handle_starttag(self, tag, attrs):
        item = dict(attrs)
        if tag == 'a':
            self.links.append((item['href'], item.get('download')))
        if tag in ('script', 'button', 'form', 'input', 'textarea'):
            self.actions.append(tag)


class DownloadTests(unittest.TestCase):
    def test_two_direct_downloads(self):
        page = Home()
        web = (ROOT/'docs/index.html').read_text(encoding='utf-8')
        intro = (ROOT/'README.md').read_text(encoding='utf-8')
        page.feed(web)
        self.assertEqual(page.actions, [])
        self.assertEqual(len(page.links), 2)
        targets = [downloads.PHONE, downloads.DESKTOP]
        for target, (href, name) in zip(targets, page.links):
            self.assertEqual('docs/' + href, target)
            self.assertEqual(name, Path(target).name)
            self.assertTrue((ROOT/target).is_file())
        prefix = ('https://github.com/liuhaisi2026212-maker/taishang-laojun/releases/'
                  f'download/v{build_views.VERSION}/')
        urls = re.findall(r'\[(?:手机下载 TXT|电脑下载 ZIP)\]\(([^)]+)\)', intro)
        self.assertEqual(urls, [prefix + 'taishang-laojun.txt', prefix + 'taishang-laojun-desktop.zip'])
        for phrase in ['试用', '体验', '一条视频就算火了', '复制精简版', 'npx ', '挑战']:
            self.assertNotIn(phrase, web + intro)
        self.assertIn('辛苦拍了一整天，别人一秒就划走了？', re.sub('<[^>]*>', '', web))

    def test_text_is_full_attachment(self):
        self.assertEqual((ROOT/downloads.PHONE).read_bytes(),
                         (ROOT/'bot-prompt/liuye-bot-lite.md').read_bytes())
        raw = (ROOT/downloads.PHONE).read_text(encoding='utf-8')
        self.assertLess(len(raw), 8000)
        self.assertIn('版本 ' + build_views.VERSION, raw[:150])
        self.assertNotIn('/Users/', raw)

    def test_desktop_download_is_fresh_and_portable(self):
        archive = ROOT / downloads.DESKTOP
        downloads.check_desktop(archive)
        with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(archive) as z:
            for item in z.infolist():
                self.assertTrue(item.flag_bits & 0x800, item.filename)
                self.assertNotIn('.laojun-private', item.filename)
                self.assertNotIn('..', item.filename.split('/'))
                self.assertNotIn('\\', item.filename)
                self.assertLess(len(item.filename), 190)
            z.extractall(d)
            folder = Path(d) / '太上老君-个人编导'
            self.assertTrue((folder/'AGENTS.md').is_file())
            self.assertTrue((folder/'.laojun-workspace').is_file())
            self.assertEqual(len(list((folder/'.agents/skills').glob('*/SKILL.md'))), 1)
            self.assertIn('v' + build_views.VERSION, (folder/'使用前先读.md').read_text(encoding='utf-8'))

    def test_import_zip_matches_project_skill(self):
        base = '太上老君-个人编导/'
        skill = base + '.agents/skills/' + NAME + '/'
        with zipfile.ZipFile(ROOT / downloads.DESKTOP) as desktop:
            files = {f[len(skill):]: desktop.read(f) for f in desktop.namelist()
                     if f.startswith(skill)}
            with zipfile.ZipFile(BytesIO(desktop.read(base + SKILL_ZIP))) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()), len(files))
                self.assertEqual(set(z.namelist()), set(files))
                self.assertEqual(sum(f.endswith('SKILL.md') for f in z.namelist()), 1)
                self.assertIn('name: ' + NAME + '\n', z.read('SKILL.md').decode('utf-8'))
                self.assertIn('references/core-mind.md', files)
                for f in z.namelist():
                    self.assertTrue(f == 'SKILL.md' or f.startswith(('references/', 'scripts/')))
                    self.assertFalse(any(part.startswith('.') for part in f.split('/')))
                    self.assertEqual(z.read(f), files[f])

    def test_agent_instructions_follow_the_download(self):
        with zipfile.ZipFile(ROOT / downloads.DESKTOP) as desktop:
            guide = desktop.read('太上老君-个人编导/使用前先读.md').decode('utf-8')
        for text in (guide, (ROOT/'docs/index.html').read_text(encoding='utf-8'),
                     (ROOT/'README.md').read_text(encoding='utf-8')):
            for word in ('WorkBuddy', '豆包工作', 'Hermes Agent', '爱马仕', 'Codex',
                         'DeepSeek Harness', 'dsh', '反重力', 'Antigravity',
                         'Claude Code', 'OpenClaw', SKILL_ZIP):
                self.assertIn(word, text)
            self.assertNotIn('太上老君-Codex.zip', text)
        for word in ('~/.hermes/skills/', '.agents/skills/' + NAME, 'SKILL.md',
                     'references', 'scripts', '不要整包', '未加密'):
            self.assertIn(word, guide)

    def test_rejects_extra_user_data(self):
        with tempfile.TemporaryDirectory() as d:
            replacement = Path(d)/'wrong.zip'
            replacement.write_bytes((ROOT/downloads.DESKTOP).read_bytes())
            with zipfile.ZipFile(replacement, 'a') as bad:
                bad.writestr('太上老君-个人编导/.laojun-private/director.json', b'{}')
            with self.assertRaises(ValueError):
                downloads.check_desktop(replacement)


if __name__ == '__main__':
    unittest.main()
