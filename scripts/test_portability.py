"""Regression checks for UTF-8 I/O, Windows Markdown links, and compliance linter."""
from pathlib import Path
import hashlib
import importlib.util
import json
import ntpath
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import build_mindmap
import build_views
import check_package


def load_compliance_linter():
    script_path = build_views.ROOT / 'skills/taishang-laojun/scripts/compliance_linter.py'
    spec = importlib.util.spec_from_file_location('compliance_linter', script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, script_path


class PortabilityTests(unittest.TestCase):
    def test_coaching_in_standalone_views(self):
        for lite in (False, True):
            view = build_views.render(bot=True, lite=lite)
            with self.subTest(lite=lite):
                self.assertEqual(view.count('# 陪一个人做自己的账号'), 1)
                for phrase in ('感知难度', '没有测量尺度', '养成自己的编导',
                               '不能独自证明', '删掉它以后', '谁看到了什么',
                               '只对这条有效', '只要成品时直接交', '不假装永久记得'):
                    self.assertIn(phrase, view, msg=phrase)
                self.assertNotIn('](references/creator-coach.md)', view)
                self.assertNotIn('最后只问一个', view)

    def test_teaching_quotes_and_story_order(self):
        # Pin the wording independently from the generator, including qualifiers.
        phrases = (
            '观众对利益的感知，取决于他距离这个利益有多远。',
            '利益越大，未必越有吸引力。观众越容易想象自己获得这个利益，吸引力往往越强。',
            '内容吸引力 ≈ 预期收益 × 获得收益的可信度 ÷ 感知难度',
            '观众产生需求之前，先让他产生兴趣。',
            '没兴趣 → 感到跟自己有关 → 产生好奇 → 发现价值 → 想要获得 → 相信自己也可以。',
            '创作者想让观众产生的感受，不应该直接变成台词。',
            '真正高级的表达，是设计一个场景，让观众自己产生那个感受。',
            '观众自己得出的结论，通常比创作者直接灌输的结论更有说服力。',
            '信息密度应该包含心理价值。',
            '一句话即使没有提供新的知识，也可能非常重要。',
            '删掉它以后，观众损失了什么？',
            '一条视频可以同时满足不同人群的不同需求。',
            '同样一条奶茶广告，普通人看到的是自己可以学会的技能，老板看到的是自己愿意购买的服务。',
            '通过同一个可验证的结果，让不同身份的观众分别发现属于自己的价值。',
            '不需要同时写两段营销文案，也不需要分别向两种人推销。',
        )
        stories = (
            ('你有没有想过，观众可能非常想赚钱，但他并不相信自己能赚到你说的这笔钱。',
             '当你告诉他可以用 AI 接商单赚钱的时候，你想到的是收益，他想到的却可能是自己不会 AI、没有客户、没有渠道。',
             '你只告诉了他一个好处，他却在心里替自己列出了五个做不到的理由。',
             '所以，' + phrases[1], '你现在需要考虑的是，能不能先让他看到一个离自己足够近的好处？'),
            ('我不会 AI。','我不会做视频。','我没有客户。','我没有渠道。','我真的能接到单吗？'),
            ('空杯子来代替一下啊','哎，这奶茶不就来了吗？','总不能让你先嘬一口',
             '隔着屏幕就能想象出','珍珠有多弹，鲜奶有多丝滑，黑糖怎么挂杯。'),
            ('你家的垃圾桶，买什么样的垃圾袋最合适？','平铺宽 45、50',
             '我家这桶得买多大的呀？','挨个往桶上套一遍','差的那一截给我标红。'),
        )
        for name in ['skills/taishang-laojun/references/core-mind.md', *build_views.GENERATED]:
            with self.subTest(path=name):
                view = self.read_view(name)
                self.assertEqual(view.count('## 柳爷的思考与表达'), 1)
                section = view.split('## 柳爷的思考与表达')[1].split('### 从一个案例提炼')[0]
                lines = [line[2:] for line in section.splitlines() if line.startswith('> ')]
                for phrase in phrases:
                    self.assertIn(phrase, lines, msg=phrase)
                quoted = ' '.join(lines)
                for story in stories:
                    pos = 0
                    for fragment in story:
                        pos = quoted.index(fragment, pos) + len(fragment)
                self.assertNotIn('老照片', section)
                self.assertIn('点名要原话，只给对应原文', section)

    def test_approved_teaching_passages(self):
        # Reviewed wording, punctuation and order. Recheck against the originals
        # before changing this digest. Never regenerate it as part of a build.
        expected = "0b377cd4166b9e73f8f450be9372fa456dadbc87dd38f679737d764e13f098ba"
        for name in ['skills/taishang-laojun/references/core-mind.md', *build_views.GENERATED]:
            with self.subTest(path=name):
                view = self.read_view(name)
                section = view.split('## 柳爷的思考与表达')[1].split('### 从一个案例提炼')[0]
                lines = [line[2:] for line in section.splitlines() if line.startswith('> ')]
                additions = (
                    "做完往商品详情页上一放，哎，你看，这就是代码视频的好处，它能把文字和实拍展示不出来的东西，直观地甩到你面前，让你秒懂。",
                    "要把这些细节全实拍出来，可得花不少钱。那可用代码能做到什么程度呢？咱们来看一下。",
                )
                for anchor, extra in zip(("差的那一截给我标红。", "黑糖怎么挂杯。"), additions):
                    idx = next(i for i, line in enumerate(lines) if line.endswith(anchor))
                    self.assertEqual(lines.pop(idx + 1), extra)
                self.assertEqual(len(lines), 37)
                self.assertEqual(hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest(),
                                 expected, 'Check quoted wording and order against reviewed originals')
                self.assertIn('只索取公式原文时，单独给出公式，不附说明。', section)
                self.assertIn('解释或应用公式时要说明它只是思考提示', section)

    def test_lite_standalone_and_selection(self):
        view = build_views.render(bot=True, lite=True)
        self.assertLess(len(view), 8000)
        self.assertNotIn('完整版 Bot 文件 liuye-bot-prompt.md 中有该章节', view)
        for phrase in ('没有贴切的就不引', '不硬套原故事', '只要作品时不附档案', '换对话可由本人贴回'):
            self.assertIn(phrase, view, msg=phrase)

    def test_phone_copy_keeps_the_business_section(self):
        src = build_views.ROOT / 'skills/taishang-laojun/references/creator-coach.md'
        raw = build_views.body(src)
        section = raw[raw.index('## 想用内容带来生意时'):raw.index('## 陪着复盘')].strip()
        self.assertIn('来源不明、老客续单分开算', section)
        self.assertIn('不猜他嫌贵', section)
        for target in ('bot-prompt/liuye-bot-lite.md', 'bot-prompt/liuye-bot-prompt.md',
                       'docs/start/lite.txt'):
            content = (build_views.ROOT / target).read_text(encoding='utf-8')
            self.assertEqual(content.count(section), 1, target)
        self.assertEqual((build_views.ROOT / 'docs/start/lite.txt').read_bytes(),
                         (build_views.ROOT / 'bot-prompt/liuye-bot-lite.md').read_bytes())

        self.assertEqual(self.read_view('docs/start/太上老君.txt'),
                         self.read_view('bot-prompt/liuye-bot-lite.md'))

    def read_view(self, name):
        return (build_views.ROOT / name).read_text(encoding='utf-8')

    def test_windows_links_match_published_views(self):
        expected = (build_views.ROOT / 'docs/formulas.md').read_text(encoding='utf-8')
        with patch('os.path.relpath', ntpath.relpath):
            self.assertEqual(build_views.render(), expected)

    def test_build_and_check_with_gbk_default(self):
        # Work on a copy so the test never regenerates the user's repository.
        original_open = Path.open

        def gbk_open(path, mode='r', buffering=-1, encoding=None, errors=None, newline=None):
            if 'b' not in mode and encoding is None:
                encoding = 'gbk'
            # Reproduce Windows text writes on systems that default to LF.
            if 'b' not in mode and 'w' in mode and newline is None:
                newline = '\r\n'
            return original_open(path, mode, buffering, encoding, errors, newline)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'repo'
            shutil.copytree(build_views.ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            expected = {name: (root / name).read_bytes() for name in
                        list(build_views.GENERATED) + list(build_mindmap.VIEWS)}
            with patch.object(build_views, 'ROOT', root), \
                    patch.object(Path, 'open', gbk_open), patch('os.path.relpath', ntpath.relpath):
                build_views.main()
                check_package.check()
            for name, content in expected.items():
                self.assertEqual((root / name).read_bytes(), content)


class ComplianceLinterTests(unittest.TestCase):
    def setUp(self):
        self.linter, self.script = load_compliance_linter()

    def run_cli(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, str(self.script), *args],
            input=stdin,
            text=True,
            encoding="utf-8",
            capture_output=True,
        )

    def test_multi_char_superlatives_and_no_false_positives(self):
        hit = self.linter.analyze("这款东西最便宜也最好用。")
        matches = [item["match"] for item in hit["high_risks"]]
        self.assertIn("最便宜", matches)
        self.assertIn("最好用", matches)
        clean = self.linter.analyze("这个方案最便于理解，也适合最宜居的城市。")
        self.assertEqual(clean["high_count"], 0)
        self.assertEqual(clean["warn_count"], 0)

    def test_long_line_snippet_and_allow_suppresses_nested_warnings(self):
        prefix = "前面是一段很长的口播铺垫内容，用来把单行长度拉到超过八十个字，确保后面的词落在八十字之外，继续补足字数让总长度超过一百字。"
        text = prefix + "提醒大家不要相信绝对有效，也不要在公域写加微信。"
        res = self.linter.analyze(text)
        self.assertEqual(res["high_count"], 2)
        self.assertEqual(res["warn_count"], 0)
        for item in res["high_risks"]:
            self.assertIn(item["match"], item["snippet"])

        # 允许清单按整行片段放行高危词后，同位置不再被提醒项（绝对、微信）重复捞出
        allowed = self.linter.analyze(text, allow=["不要相信绝对有效", "不要在公域写加微信"])
        self.assertEqual(allowed["high_count"], 0)
        self.assertEqual(allowed["warn_count"], 0)

    def test_cli_exit_codes_and_chinese_error_messages(self):
        r_ok = self.run_cli("--text", "今天分享一条短视频复盘心得。", "--format", "json")
        self.assertEqual(r_ok.returncode, 0)
        self.assertEqual(json.loads(r_ok.stdout)["status"], "clear")

        r_high = self.run_cli("--text", "稳赚不赔，加微信领资料", "--fail-on-high")
        self.assertEqual(r_high.returncode, 1)
        self.assertIn("命中高危红线", r_high.stdout)

        with tempfile.TemporaryDirectory() as td:
            bad_bin = Path(td) / "sample.docx"
            bad_bin.write_bytes(b"PK\x03\x04")
            r_bin = self.run_cli(str(bad_bin))
            self.assertEqual(r_bin.returncode, 2)
            self.assertIn("暂不支持", r_bin.stderr)

            bad_allow = Path(td) / "gbk_allow.txt"
            bad_allow.write_bytes("中文".encode("gbk"))
            r_allow_gbk = self.run_cli("--text", "测试", "--allow", str(bad_allow))
            self.assertEqual(r_allow_gbk.returncode, 2)
            self.assertIn("UTF-8", r_allow_gbk.stderr)

            r_allow_missing = self.run_cli("--text", "测试", "--allow", str(Path(td) / "missing.txt"))
            self.assertEqual(r_allow_missing.returncode, 2)
            self.assertIn("找不到允许清单文件", r_allow_missing.stderr)

        r_mutex = self.run_cli(str(build_views.ROOT / "README.md"), "--text", "hello")
        self.assertEqual(r_mutex.returncode, 2)


if __name__ == '__main__':
    unittest.main()
