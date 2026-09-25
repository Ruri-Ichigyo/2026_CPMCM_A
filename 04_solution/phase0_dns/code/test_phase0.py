"""Independent invariants and edge cases. OpenAI Codex 辅助编写。"""
import copy
import json
import unittest
from tfg import TensorFlowGraph
from dns_scheduler import compare, schedule, peak_live_bytes
from main import synthetic_case
from evaluator_wrapper import OFFICIAL, evaluate
from official_dns import tensor_flow, make_plan, topological, derive_multicore_plan


class DiagnosticTests(unittest.TestCase):
    def test_singlecore_total_compute(self):
        for seed in range(10):
            graph = TensorFlowGraph(synthetic_case(seed, 50))
            result = compare(graph, 1)
            expected = sum(o.cycles for o in graph.operations.values())
            self.assertEqual(result['topological']['makespan_cycles'], expected)
            self.assertEqual(result['dns_velocity']['makespan_cycles'], expected)

    def test_cycle_rejected(self):
        data = dict(schema='dns-normalized-v1', tensors=[], operations=[
            dict(id='a', cycles=1, depends_on=['b']), dict(id='b', cycles=1, depends_on=['a'])])
        with self.assertRaises(ValueError):
            TensorFlowGraph(data)

    def test_multi_producer_rejected(self):
        data = dict(schema='dns-normalized-v1', tensors=[dict(id='t', size_bytes=1)],
                    operations=[dict(id=o, cycles=1, outputs=['t']) for o in ('a', 'b')])
        with self.assertRaises(ValueError):
            TensorFlowGraph(data)

    def test_empty(self):
        graph = TensorFlowGraph(dict(schema='dns-normalized-v1', tensors=[], operations=[]))
        self.assertEqual(compare(graph)['dns_velocity']['makespan_cycles'], 0)

    def test_lifetime_floor_and_memory(self):
        graph = TensorFlowGraph(dict(schema='dns-normalized-v1',
            tensors=[dict(id='in', size_bytes=10), dict(id='middle', size_bytes=20), dict(id='out', size_bytes=30)],
            operations=[dict(id='a', cycles=2, inputs=['in'], outputs=['middle']),
                        dict(id='b', cycles=3, inputs=['middle'], outputs=['out'])]))
        rows = schedule(graph)
        self.assertEqual(peak_live_bytes(graph, rows), 50)
        self.assertEqual(graph.flow_metrics(rows)['middle']['velocity_bytes_per_cycle'], 20)

    def test_join_waits_for_all_inputs(self):
        graph = TensorFlowGraph(dict(schema='dns-normalized-v1',
            tensors=[dict(id='x', size_bytes=1), dict(id='y', size_bytes=1)],
            operations=[dict(id='a', cycles=2, outputs=['x']), dict(id='b', cycles=5, outputs=['y']),
                        dict(id='c', cycles=1, inputs=['x', 'y'])]))
        rows = schedule(graph, 2, {'x': 100, 'y': 1})
        self.assertEqual(rows['c']['start'], 5)

    def test_parallelism(self):
        graph = TensorFlowGraph(dict(schema='dns-normalized-v1', tensors=[],
                                    operations=[dict(id='a', cycles=2), dict(id='b', cycles=5)]))
        self.assertEqual(compare(graph, 2)['dns_velocity']['makespan_cycles'], 5)


class OfficialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = json.loads((OFFICIAL / 'data' / 'case_001.json').read_text())
        cls.flow = tensor_flow(cls.graph, 60)

    def test_plan_contract_all_cores(self):
        for cores in range(2, 6):
            for strategy in ('topological', 'dns_velocity'):
                plan = make_plan(self.flow, cores, 64, strategy, 60, 1000, 100)
                view = derive_multicore_plan(self.graph, plan)
                self.assertEqual(view['num_cores'], cores)
                self.assertEqual(set(plan), {'node_to_subgraph', 'core_schedules'})
                # Contiguous topological intervals can only have forward edges.
                self.assertTrue(all(a < b for a, b in view['dependency_pairs']))

    def test_reproducible_and_no_input_mutation(self):
        before = copy.deepcopy(self.graph)
        a = make_plan(self.flow, 4, 64, 'dns_velocity', 60, 1000, 100)
        b = make_plan(tensor_flow(self.graph, 60), 4, 64, 'dns_velocity', 60, 1000, 100)
        self.assertEqual(a, b)
        self.assertEqual(before, self.graph)

    def test_official_capacity_and_traffic_accounting(self):
        plan = make_plan(self.flow, 4, 64, 'dns_velocity', 60, 1000, 100)
        result = evaluate(self.graph, plan)
        for peak in result['memory_peak_by_core'].values():
            self.assertLessEqual(peak['L1'], 524288)
            self.assertLessEqual(peak['UB'], 131072)
        traffic = result['data_movement_bytes']
        self.assertEqual(traffic['scheduled_copy_bytes'] - traffic['original_graph_copy_bytes'], traffic['added_copy_bytes'])

    def test_priority_only_reorders_ready_nodes(self):
        order = topological({1: set(), 2: {1}, 3: set()}, {1: {2}, 2: set(), 3: set()}, {2: 100, 3: 10})
        self.assertEqual(order, [3, 1, 2])


if __name__ == '__main__':
    unittest.main()
