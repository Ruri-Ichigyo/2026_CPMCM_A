"""Package reproducible Phase 0 delivery. OpenAI Codex 辅助编写。"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def main():
    root = Path(__file__).resolve().parents[1]
    target = root.parent / 'DNS_Phase0_编程交付.zip'
    with ZipFile(target, 'x', compression=ZIP_DEFLATED, compresslevel=6) as archive:
        selected = list(root.glob('*.md'))
        official = root.parents[1] / '00_problem' / 'official_attachment'
        for folder in (root / 'code', official, root / 'results' / 'phase0_official'):
            selected.extend(p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
        selected.extend((root / 'results').glob('cli_crosscheck.*'))
        for path in sorted(selected):
            archive.write(path, 'DNS_Phase0_编程交付/' + path.relative_to(root).as_posix())
    with ZipFile(target) as archive:
        failure = archive.testzip()
        if failure:
            raise RuntimeError(f'压缩包校验失败: {failure}')
        print(f'{target}: {len(archive.namelist())} files, {target.stat().st_size} bytes, CRC OK')


if __name__ == '__main__':
    main()
