"""Export one self-contained, progressively loaded skill from the canonical eight."""
import argparse
import os
from pathlib import Path
import re
import tempfile

from build_views import ROOT, ORDER, REFERENCES, body

NAME = 'taishang-laojun-short-video-director'
LINK = re.compile(r'(\]\()([^()\s]+)(\))')


def build(parent, root=ROOT):
    root = Path(root).resolve()
    skills = root / 'skills'
    main = skills / ORDER[0]
    parent = Path(parent).resolve()
    if parent == root or root in parent.parents:
        raise ValueError('Export outside the source repository')
    dest = parent / NAME
    if os.path.lexists(dest):
        raise FileExistsError(dest)
    files = {main / 'SKILL.md': Path('SKILL.md')}
    for name in ORDER[1:]:
        files[skills / name / 'SKILL.md'] = Path('references') / (name + '.md')
    for name in REFERENCES:
        ref = Path('references') / (name + '.md')
        files[main / ref] = ref
    for name in ['references/LICENSE', 'references/THIRD-PARTY-NOTICES.md',
                 'scripts/director.py', 'scripts/ai_tell_linter.py', 'scripts/compliance_linter.py']:
        files[main / name] = Path(name)
    for src in files:
        if src.resolve(strict=True) != src or not src.is_file():
            raise ValueError('Expected regular file inside the source tree: ' + str(src))

    def convert(src, relative):
        def relocate(m):
            target = m[2]
            if target.startswith(('https://', 'http://', 'mailto:', '#')):
                return m[0]
            path, sep, anchor = target.partition('#')
            linked = (src.parent / path).resolve()
            if linked not in files:
                raise ValueError('Unpackaged link in %s: %s' % (src.name, target))
            new = os.path.relpath(files[linked], relative.parent).replace(os.sep, '/')
            return m[1] + new + sep + anchor + m[3]
        if src.name == 'SKILL.md' and src.parent != main:
            text = body(src) + '\n'
        else:
            text = src.read_text(encoding='utf-8')
        if src == main / 'SKILL.md':
            text = text.replace('name: ' + ORDER[0] + '\n', 'name: ' + NAME + '\n', 1)
            if not text.startswith('---\nname: ' + NAME + '\n'):
                raise ValueError('Unexpected main skill metadata')
        return LINK.sub(relocate, text)

    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(parent)) as temp:
        output = Path(temp) / NAME
        for src, relative in files.items():
            target = output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if src.name == 'SKILL.md' or src.stem in REFERENCES:
                target.write_bytes(convert(src, relative).encode('utf-8'))
            else:
                target.write_bytes(src.read_bytes())
        if os.path.lexists(dest):
            raise FileExistsError(dest)
        output.rename(dest)
    return dest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path, help='New or existing export parent outside this project')
    print(build(parser.parse_args().parent))
