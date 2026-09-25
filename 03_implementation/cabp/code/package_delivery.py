"""Create a self-contained CABP programming delivery after final audit passes."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from official import PROJECT, REPO, LEGACY


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=REPO.parent/'CABP_完整编程交付.zip')
    args=parser.parse_args()
    audit=json.loads((PROJECT/'reports/final_audit.json').read_text())
    if not audit.get('valid') or not audit.get('complete_100_cases'):
        raise RuntimeError('Complete the 100-case audit before labeling a delivery complete')
    paths=[]
    for folder in (PROJECT,LEGACY/'code',REPO.parent/'00_problem'/'official_attachment',LEGACY/'results/phase0_official'):
        paths.extend(p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    paths += [REPO/'README_项目总览.md',REPO/'repository_tree.json']
    # Preserve every original blob so the delivered snapshot can pass the
    # same source-integrity audit after extraction on another machine.
    tree=json.loads((REPO/'repository_tree.json').read_text())
    for entry in tree['tree']:
        if entry['type']=='blob':
            path=REPO/entry['path']
            if not path.is_file():
                raise FileNotFoundError(f'Missing original repository file: {path}')
            paths.append(path)
    runtime_archive=REPO/'runtime/pypy3.11-v7.3.20-linux64.tar.bz2'
    if runtime_archive.exists():
        paths.append(runtime_archive)
    with zipfile.ZipFile(args.output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as archive:
        for path in sorted(set(paths)):
            archive.write(path,'2026_CPMCM_A/'+path.relative_to(REPO).as_posix())
    with zipfile.ZipFile(args.output) as archive:
        bad=archive.testzip()
        if bad:
            raise RuntimeError(f'Archive CRC error: {bad}')
        count=len(archive.namelist())
    digest=hashlib.sha256()
    with args.output.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):
            digest.update(chunk)
    print(json.dumps(dict(path=str(args.output),bytes=args.output.stat().st_size,files=count,
                         sha256=digest.hexdigest(),crc_valid=True),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
