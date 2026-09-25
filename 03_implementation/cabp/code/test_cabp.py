"""CABP structural and evaluator checks. OpenAI Codex 辅助编写。"""
import copy
import json
import unittest
from cabp import Graph, repair_acyclic, merge_hotspots, heft_schedule, build_plan, topo
from official import ATTACHMENT, evaluate


def chain_graph():
    return dict(ops=[dict(id=i, op='ADD', pipe='PIPE_V', cycles=10) for i in range(4)],
                tensors=[dict(id=10+i, pos='UB', size=8) for i in range(3)],
                edges=[e for i in range(3) for e in [dict(source=i, target=10+i), dict(source=10+i, target=i+1)]])


class StructuralTests(unittest.TestCase):
    def test_cyclic_quotient_repaired_without_edge_loss(self):
        graph = Graph(chain_graph())
        original = {0: 0, 1: 1, 2: 0, 3: 1}
        with self.assertRaises(ValueError):
            topo(*graph.quotient(original))
        mapping, audit = repair_acyclic(graph, original)
        self.assertTrue(audit['repaired'])
        self.assertEqual(len(set(mapping.values())), 4)
        topo(*graph.quotient(mapping))
        self.assertEqual(graph.pred[2], {1})

    def test_acyclic_partition_unchanged(self):
        graph = Graph(chain_graph())
        mapping = {0: 0, 1: 0, 2: 1, 3: 1}
        result, audit = repair_acyclic(graph, mapping)
        self.assertFalse(audit['repaired'])
        self.assertEqual(result, mapping)

    def test_heft_obeys_dependencies(self):
        graph = Graph(chain_graph())
        plan, audit = heft_schedule(graph, {v: v for v in range(4)}, 2)
        flat = {sg for order in plan['core_schedules'] for sg in order}
        self.assertEqual(flat, set(range(4)))
        ranks = audit['upward_ranks']
        self.assertTrue(all(ranks[i] > ranks[i+1] for i in range(3)))

    def test_capacity_merge_guard(self):
        graph = Graph(chain_graph())
        mapping = {v: v for v in range(4)}
        result, events = merge_hotspots(graph, mapping, 2, {'UB': 1, 'L1': 1}, 1)
        self.assertEqual(result, mapping)
        self.assertTrue(any(e['reason'] == 'conservative_capacity_bound' for e in events))

    def test_merge_keeps_parallel_tasks(self):
        graph = Graph(chain_graph())
        mapping = {0: 0, 1: 0, 2: 1, 3: 1}
        result, events = merge_hotspots(graph, mapping, 2, {'UB': 100, 'L1': 100})
        self.assertEqual(result, mapping)
        self.assertEqual(events[0]['reason'], 'preserve_task_parallelism')

    def test_tensor_fanout_dedup(self):
        raw = chain_graph()
        raw['edges'].append(dict(source=10, target=2))
        graph = Graph(raw)
        comm = graph.communication({0: 0, 1: 1, 2: 1, 3: 1})
        self.assertEqual(comm[0, 1], 8)

    def test_safe_hotspot_merge_is_accepted(self):
        graph = Graph(chain_graph())
        mapping = {v: v for v in range(4)}
        result, events = merge_hotspots(graph, mapping, 2, {'UB': 100, 'L1': 100}, 1)
        self.assertEqual(sum(e['accepted'] for e in events), 2)
        self.assertEqual(len(set(result.values())), 2)
        topo(*graph.quotient(result))
        self.assertEqual(mapping, {v: v for v in range(4)})

    def test_hotspot_contraction_cycle_is_rejected(self):
        raw = chain_graph()
        raw['tensors'].append(dict(id=20, pos='UB', size=128))
        raw['edges'].extend([dict(source=0, target=20), dict(source=20, target=2)])
        graph = Graph(raw)
        mapping = {v: v for v in range(4)}
        result, events = merge_hotspots(graph, mapping, 2, {'UB': 1000, 'L1': 1000})
        self.assertEqual(result, mapping)
        self.assertEqual(events[0]['reason'], 'quotient_cycle')

    def test_empty_graph(self):
        graph = Graph(dict(ops=[], tensors=[], edges=[]))
        plan, _ = build_plan(graph, 3)
        self.assertEqual(plan, dict(node_to_subgraph={}, core_schedules=[[], [], []]))

    def test_single_partition(self):
        graph = Graph(chain_graph())
        plan, _ = build_plan(graph, 1)
        self.assertEqual(set(plan['node_to_subgraph'].values()), {0})


class OfficialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads((ATTACHMENT/'data/case_001.json').read_text())

    def test_seed_reproducibility_input_immutable(self):
        before = copy.deepcopy(self.raw)
        graph = Graph(self.raw)
        a, audit_a = build_plan(graph, 4, seed=0)
        b, audit_b = build_plan(graph, 4, seed=0)
        self.assertEqual(a, b)
        self.assertEqual(audit_a, audit_b)
        self.assertEqual(self.raw, before)

    def test_official_scene_a_all_cores(self):
        graph = Graph(self.raw)
        for cores in range(2, 6):
            plan, _ = build_plan(graph, cores)
            result = evaluate(self.raw, plan)
            self.assertGreater(result['makespan'], 0)
            for peak in result['memory_peak_by_core'].values():
                self.assertLessEqual(peak['L1'], 524288)
                self.assertLessEqual(peak['UB'], 131072)


if __name__ == '__main__':
    unittest.main()
