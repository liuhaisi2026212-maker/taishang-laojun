"""Ship only a fresh multi-agent workspace and its importable skill alongside the text attachment."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import os
import tempfile

PHONE = 'docs/start/太上老君.txt'
DESKTOP = 'docs/start/太上老君-电脑版.zip'


def clean_files():
    from build_director import create
    with TemporaryDirectory() as tmp:
        folder = create(Path(tmp) / '太上老君-个人编导')
        return {item.relative_to(folder.parent).as_posix(): item.read_bytes()
                for item in sorted(folder.rglob('*')) if item.is_file()}


def check_desktop(path):
    expected = clean_files()
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(expected) or set(names) != set(expected):
            raise ValueError('Unexpected paths or duplicate files in the desktop ZIP')
        for f in archive.infolist():
            if ((f.external_attr >> 16) & 0o170000) != 0o100000:
                raise ValueError('Expected regular files only')
            data = expected[f.filename]
            if f.file_size != len(data) or archive.read(f) != data:
                raise ValueError('Outdated desktop ZIP. Rebuild both downloads.')


def build_desktop(root):
    target = root / DESKTOP
    # The public artifact is generated from a clean directory, never from a user workspace.
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / 'clean.zip'
        with ZipFile(staged, mode='x') as archive:
            for name, data in clean_files().items():
                z = ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
                z.create_system = 3
                z.external_attr = 0o100644 << 16
                archive.writestr(z, data, compress_type=ZIP_DEFLATED)
        check_desktop(staged)
        os.replace(staged, target)
