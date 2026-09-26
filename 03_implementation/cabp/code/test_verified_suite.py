"""Prevent stale or nonidentical official scores from entering a rerun."""
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_verified_suite as runner


class CacheVerificationTests(unittest.TestCase):
    def test_exact_plan_problem_and_success_required(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'case_001/2cores/candidates'
            folder.mkdir(parents=True)
            plan = dict(node_to_subgraph={'1': 0}, core_schedules=[[0], []])
            (folder / 'old.plan.json').write_text(json.dumps(plan))
            receipt = folder / 'p1_old.receipt.json'
            receipt.write_text(json.dumps(dict(status='ok')))
            with gzip.open(folder / 'p1_old.result.json.gz', 'wt') as stream:
                json.dump(dict(makespan=42), stream)
            with patch.object(runner, 'OUTPUT', root), patch.object(runner, 'CACHE_ROOTS', []):
                result, origin = runner.exact_plan_cache('case_001', 2, 1, 'new', plan)
                self.assertEqual(result, dict(makespan=42))
                self.assertTrue(origin.endswith('p1_old.result.json.gz'))
                self.assertEqual(runner.exact_plan_cache('case_001', 2, 2, 'new', plan), (None, None))
                self.assertEqual(runner.exact_plan_cache('case_001', 2, 1, 'new', {}), (None, None))
                receipt.write_text(json.dumps(dict(status='error')))
                self.assertEqual(runner.exact_plan_cache('case_001', 2, 1, 'new', plan), (None, None))

    def test_source_config_and_input_hashes_must_match(self):
        manifest = dict(
            official_hashes={p.name: runner.sha256(p) for p in (runner.ATTACHMENT / 'code').glob('*.py')},
            config_sha256=runner.sha256(runner.CONFIG),
            input_hashes={'case_001': runner.sha256(runner.ATTACHMENT / 'data/case_001.json')})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'manifest.json'
            path.write_text(json.dumps(manifest))
            self.assertEqual(runner.verify_cache(root)['verified_inputs'], 1)
            for field in ('official_hashes', 'config_sha256', 'input_hashes'):
                corrupted = json.loads(json.dumps(manifest))
                if field == 'config_sha256':
                    corrupted[field] = 'wrong'
                else:
                    key = next(iter(corrupted[field]))
                    corrupted[field][key] = 'wrong'
                path.write_text(json.dumps(corrupted))
                with self.assertRaises(ValueError):
                    runner.verify_cache(root)


if __name__ == '__main__':
    unittest.main()
