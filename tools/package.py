"""Build the player ZIP and its checksum in dist. With --tag, the tag must match mod.json and the changelog."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def notes(version):
    text = (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8')
    match = re.search(rf'^## {re.escape(version)}\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not match or not match[1].strip():
        raise SystemExit(f'CHANGELOG.md has no entry for {version}')
    return match[1].strip() + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag')
    tag = parser.parse_args().tag
    manifest = json.loads((ROOT / 'mod.json').read_text(encoding='utf-8'))
    version = manifest['version']
    if tag and tag != 'v' + version:
        raise SystemExit(f'Tag {tag} does not match version {version} in mod.json')
    out = ROOT / 'dist'
    out.mkdir(exist_ok=True)
    (out / 'notes.md').write_text(notes(version), encoding='utf-8')
    images = sorted((ROOT / 'assets').glob('*.png'))
    if len(images) != 44:
        raise SystemExit(f'Expected 44 images in assets, found {len(images)}')
    files = [ROOT / name for name in ('mod.json', 'main.lua', 'README.md', 'CHANGELOG.md', 'LICENSE', 'LICENSE-Lucide.txt')] + images
    archive = out / f'MT2Milestones-{version}.zip'
    with zipfile.ZipFile(archive, 'w') as stream:
        for path in files:
            data = path.read_bytes()
            if path.name == 'README.md':
                # The screenshot stays in the repository.
                data = re.sub(rb'!\[[^\]]*\]\([^)]*\)\r?\n', b'', data)
            info = zipfile.ZipInfo(f'{manifest["id"]}/{path.relative_to(ROOT).as_posix()}', (2026, 1, 1, 0, 0, 0))
            stream.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (out / 'SHA256SUMS.txt').write_text(f'{digest}  {archive.name}\n', encoding='utf-8')
    print(archive.name, archive.stat().st_size, digest)


if __name__ == '__main__':
    main()
