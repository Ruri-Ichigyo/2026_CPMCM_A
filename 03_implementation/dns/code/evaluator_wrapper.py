"""Unmodified official evaluator adapter. OpenAI Codex 辅助编写。

Official algorithms are supplied by the contest attachment, not authored here.
"""
from pathlib import Path
import sys

OFFICIAL = Path(__file__).resolve().parents[3] / '00_problem' / 'official_attachment'
sys.path.insert(0, str(OFFICIAL / 'code'))
from evaluation_validation import read_evaluation_config, validate_graph
from multicore_cut_evaluate_problem_1 import evaluate_scene_a, read_scene_a_config
from singlecore_evaluate import evaluate_singlecore


def evaluate(graph, plan=None, config=None):
    config = str(config or OFFICIAL / 'data' / 'config.txt')
    settings = read_evaluation_config(config)
    waits = read_scene_a_config(config)
    kwargs = dict(bandwidth=settings['bandwidth'], capacity=settings['capacity'],
                  cross_core_wait=waits['task_cross_core_wait_cycles'],
                  same_core_wait=waits['task_same_core_wait_cycles'])
    return evaluate_singlecore(graph, **kwargs) if plan is None else evaluate_scene_a(graph, plan, **kwargs)
