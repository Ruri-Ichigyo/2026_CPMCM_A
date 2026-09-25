"""FastConvexClusterer must produce the same clustering as ConvexClusterer.

The fast path keeps the merge decision sequence identical while replacing the
per-edge quotient rebuild with an incremental quotient graph and the
length->=2-path contraction criterion. Run: .venv/bin/python -m pytest tests/
"""
import sys
from pathlib import Path

import networkx as nx
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(PROJECT / 'ccis_implementation'))

from convex_clustering import ConvexClusterer
from convex_clustering_fast import FastConvexClusterer


def build_dag(edges):
    g = nx.DiGraph()
    nodes = {n for e in edges for n in e}
    for n in sorted(nodes):
        g.add_node(n, exec_time=1.0)
    for a, b in edges:
        g.add_edge(a, b, tensor_size=0.0)
    return g


def run_both(dag, max_clusters=2, load_threshold=1e9):
    ranks = {n: 0.0 for n in dag.nodes()}
    slow = ConvexClusterer(dag, ranks, max_clusters, load_threshold, 0.5).cluster()
    fast = FastConvexClusterer(dag, ranks, max_clusters, load_threshold, 0.5).cluster()
    return slow, fast


def assert_same(slow, fast):
    assert set(slow) == set(fast)
    for k in slow:
        assert slow[k] == fast[k], f'cluster {k}: {slow[k]} != {fast.get(k)}'


CASES = {
    'direct edge only -> merge allowed': [(1, 2)],
    'one-way length-2 path -> must reject': [(1, 3), (3, 2)],
    'diamond -> must reject': [(1, 3), (3, 5), (1, 4), (4, 5)],
    'direct edge plus longer path -> must reject': [(1, 2), (1, 3), (3, 2)],
    'reverse length-2 path -> must reject': [(2, 3), (3, 1)],
    'disjoint pairs -> merge allowed': [(1, 2), (3, 4)],
    'chain of five': [(1, 2), (2, 3), (3, 4), (4, 5)],
}


@pytest.mark.parametrize('name', sorted(CASES))
def test_equivalence_on_synthetic_dags(name):
    dag = build_dag(CASES[name])
    slow, fast = run_both(dag)
    assert_same(slow, fast)


def test_equivalence_on_official_case_010():
    """Real DAG with 4 convexity rejections; needs the official data file."""
    case = PROJECT.parent.parent / '00_problem' / 'official_attachment' / 'data' / 'case_010.json'
    if not case.exists():
        pytest.skip('official data not available')
    sys.path.insert(0, str(PROJECT / 'code'))
    from ccis_official import build_ccis_dag
    from cabp import Graph
    from graph_analysis import analyze_graph_topology
    from benchmarks.npu_hardware_config import ATLAS_A2_SPEC

    dag = build_ccis_dag(Graph(json_load(case)))
    analysis = analyze_graph_topology(dag, ATLAS_A2_SPEC)
    slow, fast = run_both(dag, max_clusters=6, load_threshold=1.5)
    assert_same(slow, fast)


def json_load(path):
    import json
    return json.loads(path.read_text(encoding='utf-8'))
