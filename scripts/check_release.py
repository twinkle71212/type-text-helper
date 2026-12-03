"""Validate release tag, notes and the built ZIP before publishing."""
import argparse
import ast
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def version():
    tree = ast.parse((ROOT / 'app.py').read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'VERSION' for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('VERSION was not found in app.py')


def validate_tag(tag, value):
    if tag != f'v{value}':
        raise ValueError(f'Tag {tag!r} does not match app version v{value}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--tag')
    parser.add_argument('--artifacts', action='store_true')
    args = parser.parse_args()
    value = version()
    if args.tag:
        validate_tag(args.tag, value)
    if not (ROOT / f'docs/releases/v{value}.md').is_file():
        raise ValueError('Release notes are missing for the current version')
    if args.artifacts:
        archive = ROOT / f'dist/TypeTextHelper-{value}-windows-x64.zip'
        checksum = ROOT / 'dist/SHA256SUMS.txt'
        expected = f'{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}'
        if checksum.read_text(encoding='ascii').strip() != expected:
            raise ValueError('Artifact checksum mismatch')
        with zipfile.ZipFile(archive) as data:
            if data.testzip() is not None:
                raise ValueError('ZIP integrity check failed')
            names = data.namelist()
            if not any(n.endswith('/TypeTextHelper.exe') for n in names):
                raise ValueError('The executable is missing from the portable ZIP')
            for name in names:
                parts = Path(name).parts
                if name.startswith(('/', '\\')) or '..' in parts or '.git' in parts:
                    raise ValueError('Invalid archive member')
    print(f'Release v{value}: validation passed')


if __name__ == '__main__':
    main()
