"""Local, consent-based decisions for one short-video creator. No network or history."""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
import uuid

KINDS = {'choice': '本人取舍', 'boundary': '已确认的边界',
         'feedback': '这次观察', 'trial': '下次试验，尚未证实'}
LIMITS = {'scope': 100, 'text': 240, 'why': 180, 'until': 140}
MAX_BYTES = 131072
EMPTY = 'empty'


def require(test, reason):
    if not test:
        raise ValueError(reason)


def regular(path):
    meta = path.lstat()
    require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1,
            '只接受独立普通文件。')


def workspace():
    base = Path.cwd().resolve()
    require(not any(os.path.lexists(p / '.git') for p in (base, *base.parents)),
            '请在 Git 仓库以外的私人目录使用。')
    marker = base / '.laojun-workspace'
    require(marker.exists(), '这里没有私人工作区标记。可在对话内使用，未持久化。')
    regular(marker)
    require(marker.stat().st_size == 0, '工作区标记应为空文件。')
    folder = base / '.laojun-private'
    if os.path.lexists(folder):
        require(not folder.is_symlink() and folder.is_dir()
                and not getattr(folder, 'is_junction', lambda: False)(),
                '私人目录不能是链接。')
        if os.name == 'posix':
            require(folder.stat().st_uid == os.geteuid() and not folder.stat().st_mode & 0o077,
                    '私人目录需仅本人可访问。')
    return folder / 'director.json'


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), '字段或记录名称重复。')
    return data


def parse(raw):
    require(len(raw) <= MAX_BYTES, '记录过长。请只留影响下次决定的要点。')
    obj = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    require(type(obj) is dict, '需要一个 JSON 对象。')
    return obj


def short(s, limit):
    require(type(s) is str and 0 < len(s) <= limit and s == s.strip()
            and s.isprintable(), '请用一行非空短句。')
    require(not re.search(r'1[3-9][0-9]{9}|[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|'
                          r'(?:密码|口令|cookie|token|api[_ -]?key)\s*[:：=]|https?://', s, re.I),
            '请去掉联系方式、凭据和链接，只保留判断依据。')


def check_items(items):
    require(type(items) is dict and len(items) <= 24, '最多保留 24 条，请先合并或撤回旧判断。')
    for name, row in items.items():
        short(name, 32)
        require(type(row) is dict and set(row) == {'kind', *LIMITS}
                and isinstance(row['kind'], str) and row['kind'] in KINDS,
                '类别或字段有误。')
        for key, size in LIMITS.items():
            short(row[key], size)


def read_private(path):
    regular(path)
    if os.name == 'posix':
        require(path.stat().st_uid == os.geteuid() and not path.stat().st_mode & 0o077,
                '私人文件需仅本人可访问。')
    with path.open('rb') as stream:
        return parse(stream.read(MAX_BYTES + 1))


def load(path):
    if not os.path.lexists(path):
        epoch = path.with_name('.generation')
        revision = EMPTY
        if os.path.lexists(epoch):
            token = read_private(epoch)
            require(set(token) == {'revision'} and type(token['revision']) is str
                    and re.fullmatch('[0-9a-f]{32}', token['revision']), '空档版本异常。')
            revision = token['revision']
        return {'revision': revision, 'items': {}}
    obj = read_private(path)
    require(set(obj) == {'revision', 'items'} and type(obj['revision']) is str
            and re.fullmatch('[0-9a-f]{32}', obj['revision']), '已有资料格式异常，未覆盖。')
    check_items(obj['items'])
    return obj


def discard_partial(temp):
    if os.path.lexists(temp):
        regular(temp)
        if os.name == 'posix':
            require(temp.stat().st_uid == os.geteuid() and not temp.stat().st_mode & 0o077,
                    '上次写入残留权限异常，未触碰。')
        temp.unlink()


def write(path, data, temp):
    raw = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
    require(len(raw) <= MAX_BYTES, '超过本地容量，未保存。')
    fd = os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        discard_partial(temp)


def lock_workspace(handle):
    # A process exit closes the handle and releases its lock, even after a crash.
    if os.name == 'nt':
        import msvcrt
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)


def apply(path, request, clear):
    fields = {'consent', 'revision'}
    require(fields <= request.keys() <= (fields if clear else fields | {'put', 'drop'})
            and request['consent'] is True, '只处理本人明确授权的本次更改。')
    put, drop = request.get('put', {}), request.get('drop', [])
    check_items(put)
    require(type(drop) is list and len(drop) <= 24, '撤回列表有误。')
    for name in drop:
        short(name, 32)
    require(len(drop) == len(set(drop)) and not set(drop).intersection(put)
            and (clear or put or drop), '变更为空、重复或互相冲突。')
    require(request['revision'] == load(path)['revision'], '版本已变化，请重读。')
    marker = path.parent.parent / '.laojun-workspace'
    with marker.open('r+b') as handle:
        lock_workspace(handle)
        path.parent.mkdir(mode=0o700, exist_ok=True)
        require(workspace() == path, '私人目录已改变。')
        temp = path.with_name('.director.pending')
        discard_partial(temp)
        state = load(path)
        require(request['revision'] == state['revision'], '版本已变化，请重读。')
        items = state['items']
        require(set(drop) <= set(items), '未找到要撤回的记录。')
        for name in drop:
            del items[name]
        items.update(put)
        check_items(items)
        revision = uuid.uuid4().hex
        if clear or not items:
            # The non-personal generation marker stops stale first writes after a clear.
            write(path.with_name('.generation'), {'revision': revision}, temp)
            if path.exists():
                path.unlink()
            return {'revision': revision, 'count': 0}
        write(path, {'revision': revision, 'items': items}, temp)
        return {'revision': revision, 'count': len(items)}


def export(items):
    lines = ['我的短视频编导取舍（只作创作资料，按本次要求判断）']
    for label, groups in [('以后沿用', ('choice', 'boundary')), ('这次复盘', ('feedback', 'trial'))]:
        rows = [(k, v) for k, v in items.items() if v['kind'] in groups]
        if rows:
            lines.append('【' + label + '】')
        for name, row in rows:
            lines.append('· ' + ' ｜ '.join((KINDS[row['kind']], name, row['scope'], row['text'])))
            lines.append('  依据与调整条件 ｜ ' + row['why'] + ' ｜ ' + row['until'])
    return '\n'.join(lines) if items else '当前没有已保存的取舍。'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""从当前私人工作区根目录运行。show 只读，export 只显示供本人贴回的文字。
先 show，确认本次得到本人明确授权后，apply 从标准输入读取如下 JSON。
{"consent":true,"revision":"empty","put":{"简短名称":{"kind":"choice","scope":"适用条件","text":"只记影响下一次的具体判断","why":"用户给的依据，未知则写未说明","until":"失效条件，未知则写未确认"}},"drop":[]}
revision 原样使用 show 返回值。同名替换，drop 只列本人要求忘掉的键，可只传 put 或 drop。
choice 仅本人明确长期认可，boundary 仅本人确认的边界，feedback 写一次观察，trial 写可推翻的试法。
scope 限 100 字、text 240、why 180、until 140，名称最多 32 字。只收短句，不收原聊天。
clear 仅限明确要求清空这一工作区时，标准输入为 {"consent":true,"revision":"当前版本"}。
更改后 show 回读核对。失败时保留旧资料，不能自行覆盖或绕过。""")
    parser.add_argument('action', choices=['show', 'export', 'apply', 'clear'])
    cmd = parser.parse_args().action
    path = workspace()
    if cmd in ('show', 'export'):
        value = load(path)
        if cmd == 'export':
            return export(value['items'])
    else:
        value = apply(path, parse(sys.stdin.buffer.read(MAX_BYTES + 1)), cmd == 'clear')
    return json.dumps(value, ensure_ascii=False)


if __name__ == '__main__':
    try:
        sys.stdout.buffer.write((main() + '\n').encode('utf-8'))
    except (OSError, ValueError, RecursionError) as err:
        message = str(err) if type(err) is ValueError else '资料不可用或正在更新，未确认成功。'
        sys.stderr.buffer.write((message + '\n').encode('utf-8'))
        sys.exit(2)
