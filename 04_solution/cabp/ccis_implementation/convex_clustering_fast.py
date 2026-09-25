"""Equivalence-verified fast path for CCIS convex clustering.

The original ``ConvexClusterer`` re-derives the quotient graph and recounts
active clusters for every candidate edge (O(E·(V+E))). This module keeps the
merge decision sequence byte-identical while replacing the per-candidate
copy+toposort with:

1. Incremental active-cluster count and cluster load (merges are the only
   operations that change them).
2. An incrementally maintained quotient graph.
3. Pearce-Kelly style cycle detection for each candidate contraction: with
   ``ord`` a valid topological order, adding edge (x,y) creates a cycle iff
   x is reachable from y through the ord-window [ord[y], ord[x]]; accepted
   backward edges trigger a window re-toposort. A candidate merge is applied
   as a transaction (remove v's edges, add redirects); any detected cycle
   rolls the transaction back, matching the original's read-only check.
   Direct u-v edges contract to dropped self-loops, exactly like the
   original's redirect+delete construction.
"""
import networkx as nx


class FastConvexClusterer:
    """Same merge order, same rejections, same final clusters as ConvexClusterer."""

    def __init__(self, graph, upward_ranks, max_clusters, load_threshold, lambda_param):
        self.graph = graph
        self.upward_ranks = upward_ranks
        self.max_clusters = max_clusters
        self.load_threshold = load_threshold
        self.lambda_param = lambda_param
        self.node_to_cluster = {n: n for n in graph.nodes()}
        self.clusters = {n: {n} for n in graph.nodes()}
        self.load = {n: graph.nodes[n]['exec_time'] for n in graph.nodes()}
        self.active = graph.number_of_nodes()
        self.quotient = nx.DiGraph()
        self.quotient.add_nodes_from(graph.nodes())
        for src, dst in graph.edges():
            self.quotient.add_edge(src, dst)
        self.ord = {n: i for i, n in enumerate(nx.topological_sort(graph))}
        self.total_load = sum(self.load.values())

    def find_cluster(self, node):
        """Iterative union-find find with path compression."""
        root = node
        while self.node_to_cluster[root] != root:
            root = self.node_to_cluster[root]
        while self.node_to_cluster[node] != root:
            self.node_to_cluster[node], node = root, self.node_to_cluster[node]
        return root

    def get_cluster_nodes(self, cluster_id):
        return self.clusters.get(cluster_id, set())

    def compute_cluster_load(self, cluster_id):
        return self.load[cluster_id]

    def compute_edge_priority(self, src, dst):
        data_size = self.graph.edges[src, dst]['tensor_size']
        rank_sum = self.upward_ranks[src] + self.upward_ranks[dst]
        return self.lambda_param * data_size + (1 - self.lambda_param) * rank_sum

    def _reaches(self, src, dst, limit_ord):
        """dst reachable from src visiting only nodes with ord <= limit_ord?"""
        ord_of = self.ord
        stack = [src]
        seen = {src}
        while stack:
            node = stack.pop()
            if node == dst:
                return True
            for succ in self.quotient.successors(node):
                if succ not in seen and ord_of[succ] <= limit_ord:
                    seen.add(succ)
                    stack.append(succ)
        return False

    def _reorder_window(self, x, y, changed):
        """Keep ord a valid topological order after inserting edge (x, y)."""
        ord_of = self.ord
        lo, hi = ord_of[y], ord_of[x]
        window = [z for z, o in ord_of.items() if lo <= o <= hi]
        positions = sorted(ord_of[z] for z in window)
        window_set = set(window)
        sub = nx.DiGraph()
        sub.add_nodes_from(window)
        q = self.quotient
        for a in window:
            for b in q.successors(a):
                if b in window_set:
                    sub.add_edge(a, b)
        for i, node in enumerate(nx.topological_sort(sub)):
            if ord_of[node] != positions[i]:
                if node not in changed:
                    changed[node] = ord_of[node]
                ord_of[node] = positions[i]

    def _try_merge(self, cluster_u, cluster_v):
        """Apply the contraction transaction; False (with full rollback) if cyclic."""
        q = self.quotient
        in_e = list(q.in_edges(cluster_v))
        out_e = list(q.out_edges(cluster_v))
        for e in in_e + out_e:
            q.remove_edge(*e)
        redirect = [(p, cluster_u) for p, _ in in_e if p != cluster_u]
        redirect += [(cluster_u, s) for _, s in out_e if s != cluster_u]

        changed_ord = {}
        added = []
        cyclic = False
        for x, y in redirect:
            if q.has_edge(x, y):
                continue
            if self.ord[x] < self.ord[y]:
                q.add_edge(x, y)
                added.append((x, y))
                continue
            if self._reaches(y, x, self.ord[x]):
                cyclic = True
                break
            q.add_edge(x, y)
            added.append((x, y))
            self._reorder_window(x, y, changed_ord)

        if cyclic:
            for e in added:
                q.remove_edge(*e)
            for node, old in changed_ord.items():
                self.ord[node] = old
            for e in in_e + out_e:
                q.add_edge(*e)
            return False

        q.remove_node(cluster_v)
        self.ord.pop(cluster_v, None)
        return True

    def merge_clusters(self, cluster_u, cluster_v):
        self.clusters[cluster_u] |= self.clusters[cluster_v]
        del self.clusters[cluster_v]
        self.node_to_cluster[cluster_v] = cluster_u
        self.load[cluster_u] += self.load[cluster_v]
        self.active -= 1

    def cluster(self):
        avg_load = self.total_load / self.max_clusters
        budget = avg_load * self.load_threshold

        edges = list(self.graph.edges())
        edge_scores = sorted(
            ((self.compute_edge_priority(u, v), u, v) for u, v in edges),
            reverse=True)

        for score, u, v in edge_scores:
            if self.active <= self.max_clusters:
                break
            cluster_u, cluster_v = self.find_cluster(u), self.find_cluster(v)
            if cluster_u == cluster_v:
                continue
            if self.load[cluster_u] + self.load[cluster_v] > budget:
                continue
            if not self._try_merge(cluster_u, cluster_v):
                continue
            self.merge_clusters(cluster_u, cluster_v)

        result = {}
        for cluster_id in set(self.find_cluster(n) for n in self.graph.nodes()):
            result[cluster_id] = self.get_cluster_nodes(cluster_id)
        return result
