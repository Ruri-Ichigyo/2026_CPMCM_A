"""Unmodified official contest interfaces. OpenAI Codex 辅助编写。"""
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]   # 03_implementation/cabp


def _find_project_root(start):
    """Locate the repository from the immutable official attachment.

    The repository was reorganized after the original experiment scripts were
    written, so a fixed number of ``parents`` is fragile.  Resolving from the
    attachment keeps every evaluator call pointed at the supplied contest
    code and data irrespective of the checkout depth.
    """
    for candidate in (start, *start.parents):
        if (candidate / '00_problem' / 'official_attachment' / 'code').is_dir():
            return candidate
    raise FileNotFoundError('could not locate 00_problem/official_attachment')


ROOT = _find_project_root(PROJECT)
ATTACHMENT = ROOT / '00_problem' / 'official_attachment'
_legacy_candidates = (ROOT / '03_implementation' / 'dns', ROOT / 'docs' / 'archive' / 'dns')
LEGACY = next((path for path in _legacy_candidates if path.is_dir()), _legacy_candidates[0])
sys.path.insert(0, str(ATTACHMENT / 'code'))
from evaluation_validation import validate_graph, read_evaluation_config
from stub_multicore_cut_and_schedule import _build_op_adjacency, _contract_excluded_copy_nodes, derive_multicore_plan
from multicore_cut_evaluate_problem_1 import evaluate_scene_a, read_scene_a_config
from multicore_cut_evaluate_problem_2 import evaluate_scene_b, read_scene_b_config
from multicore_cut_evaluate_problem_3 import evaluate_problem_3, read_cache_config
from singlecore_evaluate import evaluate_singlecore

CONFIG = ATTACHMENT / 'data' / 'config.txt'


def evaluate(graph, plan=None, problem=1):
    settings = read_evaluation_config(str(CONFIG))
    common = dict(bandwidth=settings['bandwidth'], capacity=settings['capacity'])
    if problem == 1:
        scene = read_scene_a_config(str(CONFIG))
        common.update(cross_core_wait=scene['task_cross_core_wait_cycles'],
                      same_core_wait=scene['task_same_core_wait_cycles'])
        return evaluate_singlecore(graph, **common) if plan is None else evaluate_scene_a(graph, plan, **common)
    scene = read_scene_b_config(str(CONFIG))
    common['cross_core_copy_delay'] = scene['cross_core_copy_delay_cycles']
    if problem == 2:
        return evaluate_scene_b(graph, plan, **common)
    if problem == 3:
        return evaluate_problem_3(graph, plan, **common, **read_cache_config(str(CONFIG)))
    raise ValueError('problem must be 1, 2 or 3')
