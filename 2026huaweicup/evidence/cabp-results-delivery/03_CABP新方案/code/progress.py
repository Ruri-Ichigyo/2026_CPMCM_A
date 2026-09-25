"""Read-only live progress; never label partial runs as final results."""
import argparse
from collections import Counter
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=Path(__file__).parent/'outputs/full_validation')
    args=parser.parse_args()
    manifest=json.loads((args.output/'manifest.json').read_text())
    low,high=map(int,manifest['cases'].split(':'))
    folders=sorted(args.output.glob('case_*/*cores'))
    completed=[p for p in folders if (p/'completed.json').exists()]
    active=[str(p.relative_to(args.output)) for p in folders if not (p/'completed.json').exists()]
    counts=Counter(p.parent.name for p in completed)
    scored=list(args.output.glob('case_*/*cores/candidates/*.receipt.json'))
    rejected=[]
    for path in scored:
        try:
            receipt=json.loads(path.read_text())
        except json.JSONDecodeError:  # Another worker may be saving at this instant.
            continue
        if receipt['status']!='ok':
            rejected.append(dict(path=str(path.relative_to(args.output)),error=receipt['error']))
    print(json.dumps(dict(completed_jobs=len(completed),
                         expected_jobs=(high-low+1)*len(manifest['cores']),
                         complete_cases=sum(v==len(manifest['cores']) for v in counts.values()),
                         final_result_rows=3*len(completed),scored_candidates=len(scored),
                         in_progress=active,rejected_candidates=rejected,
                         completion_file_exists=(args.output/'completion.json').exists()),
                     ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
