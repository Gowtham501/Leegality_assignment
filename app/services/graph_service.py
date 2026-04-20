"""In-memory directed graph with Dijkstra shortest-path computation and node/edge caches."""
import heapq
from collections import defaultdict
from app.models import Node, Edge


class Graph:
    def __init__(self):
        self.adj = defaultdict(dict)   # {src: {dst: latency}}
        self.nodes = set()             # O(1) node existence checks — no DB needed
        self.edges = set()             # O(1) edge duplicate checks — no DB needed

    # ── Node cache ───────────────────────────────────────────────────────

    def has_node(self, name: str) -> bool:
        return name in self.nodes

    def add_node(self, name: str):
        self.nodes.add(name)

    def remove_node(self, name: str):
        self.nodes.discard(name)
        # Remove from adjacency list and edge cache
        for dst in list(self.adj.pop(name, {}).keys()):
            self.edges.discard((name, dst))
        for src, neighbours in self.adj.items():
            if name in neighbours:
                neighbours.pop(name)
                self.edges.discard((src, name))

    # ── Edge cache ───────────────────────────────────────────────────────

    def has_edge(self, src: str, dst: str) -> bool:
        return (src, dst) in self.edges

    def add_edge(self, src: str, dst: str, latency: float):
        self.adj[src][dst] = latency
        self.edges.add((src, dst))

    def remove_edge(self, src: str, dst: str):
        self.adj[src].pop(dst, None)
        self.edges.discard((src, dst))

    # ── Dijkstra ─────────────────────────────────────────────────────────

    def shortest_path(self, src: str, dst: str):
        """Dijkstra's algorithm. Returns (total_latency, path_list) or None."""
        dist = {src: 0.0}
        parent = {src: None}
        pq = [(0.0, src)]

        while pq:
            d, u = heapq.heappop(pq)
            if u == dst:
                return d, self._build_path(parent, dst)
            if d > dist.get(u, float("inf")):
                continue
            for v, w in self.adj.get(u, {}).items():
                nd = d + w
                if nd < dist.get(v, float("inf")):
                    dist[v] = nd
                    parent[v] = u
                    heapq.heappush(pq, (nd, v))
        return None

    @staticmethod
    def _build_path(parent, dst):
        path = []
        cur = dst
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        path.reverse()
        return path

    # ── Bootstrap from DB ────────────────────────────────────────────────

    def load_from_db(self):
        """Bootstrap all caches from persisted data."""
        for n in Node.query.all():
            self.nodes.add(n.name)
        for e in Edge.query.all():
            self.adj[e.source][e.destination] = e.latency
            self.edges.add((e.source, e.destination))


graph = Graph()
