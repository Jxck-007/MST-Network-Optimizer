import heapq
import time

class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
    
    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]
    
    def union(self, a, b):
        root_a = self.find(a)
        root_b = self.find(b)
        
        if root_a == root_b:
            return False
        
        if self.rank[root_a] < self.rank[root_b]:
            self.parent[root_a] = root_b
        elif self.rank[root_a] > self.rank[root_b]:
            self.parent[root_b] = root_a
        else:
            self.parent[root_b] = root_a
            self.rank[root_a] += 1
        
        return True


def kruskal(n, edges):
    start_time = time.time()
    
    sorted_edges = sorted(edges, key=lambda x: x[2])
    dsu = DSU(n)
    mst = []
    total_cost = 0
    
    for u, v, weight in sorted_edges:
        if dsu.union(u, v):
            mst.append((u, v, weight))
            total_cost += weight
            if len(mst) == n - 1:
                break
    
    execution_time = time.time() - start_time
    
    return mst, total_cost, {
        'algorithm': 'Kruskal',
        'execution_time': execution_time,
        'is_complete': len(mst) == n - 1
    }


def prim(n, adj_list):
    start_time = time.time()
    
    visited = [False] * n
    min_heap = [(0, 0, -1)]
    mst = []
    total_cost = 0
    
    while min_heap:
        weight, u, parent = heapq.heappop(min_heap)
        
        if visited[u]:
            continue
        
        visited[u] = True
        
        if parent != -1:
            mst.append((parent, u, weight))
            total_cost += weight
        
        for v, w in adj_list[u]:
            if not visited[v]:
                heapq.heappush(min_heap, (w, v, u))
    
    execution_time = time.time() - start_time
    
    return mst, total_cost, {
        'algorithm': 'Prim',
        'execution_time': execution_time,
        'is_complete': len(mst) == n - 1
    }


def build_adjacency_list(n, edges):
    adj_list = [[] for _ in range(n)]
    for u, v, w in edges:
        adj_list[u].append((v, w))
        adj_list[v].append((u, w))
    return adj_list


def validate_network(n, edges):
    if n <= 0:
        return False, "Number of vertices must be positive"
    
    if not isinstance(edges, list):
        return False, "Edges must be a list"
    
    for edge in edges:
        if len(edge) != 3:
            return False, "Each edge must have (u, v, weight)"
        
        u, v, w = edge
        
        if not isinstance(u, int) or not isinstance(v, int):
            return False, f"Vertex indices must be integers"
        
        if u < 0 or u >= n or v < 0 or v >= n:
            return False, f"Vertex index out of range: {u}, {v}"
        
        if not isinstance(w, (int, float)):
            return False, f"Weight must be numeric"
        
        if w <= 0:
            return False, f"Weight must be positive"
        
        if u == v:
            return False, f"Self-loops not allowed"
    
    return True, None


def compute_mst(n, edges, algorithm='kruskal'):
    is_valid, error_msg = validate_network(n, edges)
    if not is_valid:
        return {
            'mst': [],
            'total_cost': 0,
            'algorithm': algorithm,
            'execution_time': 0,
            'edges_count': 0,
            'is_complete': False,
            'error': error_msg
        }
    
    try:
        if algorithm.lower() == 'kruskal':
            mst, cost, details = kruskal(n, edges)
        elif algorithm.lower() == 'prim':
            adj_list = build_adjacency_list(n, edges)
            mst, cost, details = prim(n, adj_list)
        else:
            return {
                'mst': [],
                'total_cost': 0,
                'algorithm': algorithm,
                'execution_time': 0,
                'edges_count': 0,
                'is_complete': False,
                'error': f"Unknown algorithm: {algorithm}"
            }
        
        return {
            'mst': mst,
            'total_cost': cost,
            'algorithm': algorithm,
            'execution_time': details['execution_time'],
            'edges_count': len(mst),
            'is_complete': details['is_complete'],
            'error': None
        }
    
    except Exception as e:
        return {
            'mst': [],
            'total_cost': 0,
            'algorithm': algorithm,
            'execution_time': 0,
            'edges_count': 0,
            'is_complete': False,
            'error': str(e)
        }
