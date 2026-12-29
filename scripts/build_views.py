"""Build reader and standalone Bot views from the maintained skill files."""
from pathlib import Path
import os
import downloads
import re

import build_mindmap
from build_mindmap import VERSION

ROOT = Path(__file__).resolve().parents[1]
ORDER = ['taishang-laojun', 'tslj-select', 'tslj-idea', 'tslj-series', 'tslj-open', 'tslj-script', 'tslj-title', 'tslj-monetize']

def body(path):
    text = path.read_text(encoding="utf-8")
    if text.startswith('---\n'):
        text = text.split('---\n', 2)[2]
    return text.strip()

REFERENCES = ['core-mind', 'creator-coach', 'case-book', 'flavor-interview', 'material-card', 'deai-rulebook', 'edit-six-cuts', 'compliance-check', 'feedback-review']
LITE = ['core-mind', 'creator-coach']
FIRST_RULES = ('## 先读这六条（读不完全文也要守住）\n\n'
               '1. 不知道用户是谁，就不写第一人称经历：不写“我做了二十年”“上个月一个客户来找我”，不编具体案例和数字来撑开头。用已知事实或观众处境开头。\n'
               '2. 没有依据的价格、比例和损耗不编。说话方式和材料按用户最新确认的来，不能假装跨对话记得。\n'
               '3. 按请求交付。问为什么就讲取舍和反例，想练就示范和点评。只引能点破眼前误区的一句原文，没有贴切的就不引。换行业不硬套原故事。点名要原文、推演或故事，按所问范围完整保留。要口播稿默认写成一两分钟能直接念的稿。\n'
               '4. 不套模板：不要每节一个格式、三个一组地凑、满篇破折号，不用“不是……而是……”“说了这么多”“关注我，下期……”，结尾讲完最后一个有用的点就停。\n'
               '5. 只要成品时直接交。限字默认整条回答合计，先给决定和所要成品，删去多余说明。本人目标优先，拿对应的真实反馈做选择。只准选一条就别折中，不用语录替他改目标。\n'
               '6. 只有答案会改变判断时才问，一次只问一个，完成就停。\n\n')
LICENSE_NOTE = ('本体版权归柳爷，许可 CC BY-NC 4.0：https://creativecommons.org/licenses/by-nc/4.0/ 。'
                '项目：https://github.com/liuhaisi2026212-maker/taishang-laojun 。')


def sources(lite=False):
    paths = [ROOT / 'skills' / name / 'SKILL.md' for name in ORDER]
    paths += [ROOT / 'skills/taishang-laojun/references' / (name + '.md') for name in REFERENCES]
    if lite:
        paths = [p for p in paths if (p.parent.name if p.name == 'SKILL.md' else p.stem) in LITE]
    return paths


def render(bot=False, lite=False):
    included = {p.resolve() for p in sources(lite)}
    parts = []
    for path in sources(lite):
        def link(match):
            label, target = match.groups()
            if '://' in target or target.startswith('#'):
                return match.group(0)
            if bot:
                if (path.parent / target).resolve() in included:
                    return label + '（见本文件相应章节）'
                return label + '（完整版 Bot 文件 liuye-bot-prompt.md 中有该章节）'
            relative = os.path.relpath(path.parent / target, ROOT / 'docs').replace("\\", "/")
            return f'[{label}]({relative})'
        content = body(path)
        if lite and path.stem == 'core-mind':
            start = content.index('## 柳爷的思考与表达')
            content = content[start:content.index('## 附：', start)].strip()
        if lite and path.stem == 'creator-coach':
            # Keep personal coaching and feedback. Full walkthroughs live in the full Bot.
            content = (content[:content.index('## 从第一条走到')] +
                       content[content.index('## 想用内容带来生意时'):])
        parts.append(re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, content))
    if lite:
        heading = ('# 太上老君·AI炼丹炉：Bot精简版\n\n' + f'版本 {VERSION}。' +
                   '短视频编导和操盘手，陪你选方向、改作品、找出问题。详细模块、访谈与检查步骤见完整版。\n\n' + FIRST_RULES +
                   '先用本人真实素材做一件能检查的事。找选题就推荐手里有证据的一条。写稿先让陌生人认出自己的问题，下一句兑现，结尾讲完就停。只要标题就给指定数量。复盘要分开真实反馈与猜想。\n\n'
                   '不虚构身份、效果和成交，不承诺流量或收入。不替人发布或保存私人资料。涉及专业风险保留必要限制，按平台规则处理。\n\n')
        parts.append('## 许可\n\n' + LICENSE_NOTE + '第三方声明见完整版。')
    elif bot:
        heading = ('# 太上老君·AI炼丹炉：Bot完整流程\n\n' + f'版本 {VERSION}。' +
                   '本文自包含。单附件不含脚本，跳过所有脚本命令，直接按相应章节人工核对。下面“读取模块/参考”均指本文件内对应章节，不要求另找仓库路径。'
                   '按需使用章节，不按目录顺序逐项执行。宿主权限和用户请求优先；无工具能力时不假装执行。'
                   '本文件由技能源生成，不要单独维护另一套规则。\n\n' + FIRST_RULES)
        parts.append('## 分发许可与第三方说明\n\n' + LICENSE_NOTE + '本修订调整了流程与适用条件，第三方许可如下。'
                     + '\n\n' + (ROOT/'THIRD-PARTY-NOTICES.md').read_text(encoding="utf-8"))
    else:
        heading = ('# 炼丹炉配方全集\n\n' + f'版本 {VERSION}。' + '由技能源生成的人读版；案例经验和推导不等于所有赛道效果验证。'
                   '使用时按当前请求选章节，不要求完整走完所有模块。\n\n')
    return (heading + '\n\n---\n\n'.join(parts)).rstrip() + '\n'


GENERATED = {'docs/formulas.md': lambda: render(),
             'bot-prompt/liuye-bot-prompt.md': lambda: render(True),
             'bot-prompt/liuye-bot-lite.md': lambda: render(True, True),
             'docs/start/lite.txt': lambda: render(True, True),
             downloads.PHONE: lambda: render(True, True)}


def main():
    for name, build in GENERATED.items():
        (ROOT/name).write_bytes(build().encode("utf-8"))
    build_mindmap.main(ROOT)
    refs = ROOT/'skills/taishang-laojun/references'
    for name in ['LICENSE', 'THIRD-PARTY-NOTICES.md']:
        (refs/name).write_bytes((ROOT/name).read_bytes())

    downloads.build_desktop(ROOT)

if __name__ == '__main__':
    main()
