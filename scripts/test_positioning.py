"""Keep the author introduction, entry points and portable judgment rules together."""
from pathlib import Path
import re
import unittest

import build_views

ROOT = Path(__file__).resolve().parents[1]


class Positioning(unittest.TestCase):
    def test_author_words_come_before_examples(self):
        readme = (ROOT/'README.md').read_text(encoding='utf-8')
        page = (ROOT/'docs/index.html').read_text(encoding='utf-8')
        quote = re.search(r'^> (太上老君是一个编导、一个操盘手，.+卡在哪一步了。)$', readme, re.M)
        self.assertIsNotNone(quote)
        self.assertLess(quote.start(), readme.index('### 直接下载'))
        self.assertEqual(page.count(quote[1]), 1)
        self.assertLess(page.index(quote[1]), page.index('class="downloads"'))

    def test_current_release_labels(self):
        for file in ('README.md', 'docs/index.html', 'bot-prompt/liuye-bot-lite.md',
                     'bot-prompt/liuye-bot-prompt.md', 'docs/start/lite.txt'):
            text = (ROOT/file).read_text(encoding='utf-8')
            self.assertIn(build_views.VERSION, text)
            self.assertNotIn('未发布', text)

    def test_judgment_survives_export(self):
        coach = ROOT/'skills/taishang-laojun/references/creator-coach.md'
        text = coach.read_text(encoding='utf-8')
        section = text[text.index('## 判断方向'):text.index('## 什么时候讲出原句')].strip()
        for view in (build_views.render(), build_views.render(True), build_views.render(True, True)):
            self.assertIn(section, view)

if __name__ == '__main__':
    unittest.main()
