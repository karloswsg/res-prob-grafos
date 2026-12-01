"""
Island Hopping (Kattis) - Arvore Geradora Minima com Prim lazy.

Adaptado da implementacao de referencia algs4 (edge.py, min_pq.py,
lazy_prim_mst.py). As alteracoes em relacao a referencia estao marcadas
com o comentario ADAPTACAO.
"""
import sys
from collections import deque
from math import hypot


class Edge:
    """Aresta ponderada nao dirigida. Igual a algs4/edge.py."""

    def __init__(self, v, w, weight):
        self.v = v
        self.w = w
        self.weight = weight

    def __str__(self):
        return "%d-%s %.5f" % (self.v, self.w, self.weight)

    def __lt__(self, other):
        return self.weight < other.weight

    def __gt__(self, other):
        return self.weight > other.weight

    def either(self):
        return self.v

    def other(self, v):
        if v == self.v:
            return self.w
        elif v == self.w:
            return self.v
        else:
            raise Exception("invalid edge")


class MinPQ:
    """Fila de prioridade minima em heap binario. Baseada em algs4/min_pq.py."""

    def __init__(self):
        self.pq = []

    def insert(self, v):
        self.pq.append(v)
        self.swim(len(self.pq) - 1)

    def del_min(self):
        m = self.pq[0]
        self.pq[0], self.pq[-1] = self.pq[-1], self.pq[0]
        # ADAPTACAO 3:
        self.pq.pop()
        self.sink(0)
        return m

    def is_empty(self):
        return not self.pq

    def size(self):
        return len(self.pq)

    def swim(self, k):
        while k > 0 and self.pq[(k - 1) // 2] > self.pq[k]:
            self.pq[k], self.pq[(k - 1) // 2] = self.pq[(k - 1) // 2], self.pq[k]
            k = (k - 1) // 2

    def sink(self, k):
        N = len(self.pq)
        while 2 * k + 1 <= N - 1:
            j = 2 * k + 1
            if j < N - 1 and self.pq[j] > self.pq[j + 1]:
                j += 1
            if not self.pq[j] < self.pq[k]:
                break
            self.pq[k], self.pq[j] = self.pq[j], self.pq[k]
            k = j


class LazyPrimMST:
    """Prim lazy. Baseado em algs4/lazy_prim_mst.py."""

    # ADAPTACAO 1:
    def __init__(self, M):
        self.V = len(M)
        self.marked = [False for _ in range(self.V)]
        self.pq = MinPQ()
        self.mst = deque()
        self.weight = 0.0

        for v in range(self.V):
            if not self.marked[v]:
                self.prim(M, v)

    def prim(self, M, s):
        self.visit(M, s)
        # ADAPTACAO 2:
        while not self.pq.is_empty() and len(self.mst) < self.V - 1:
            e = self.pq.del_min()
            v = e.either()
            w = e.other(v)
            if self.marked[v] and self.marked[w]:
                continue
            self.mst.append(e)
            self.weight += e.weight
            if not self.marked[v]:
                self.visit(M, v)
            if not self.marked[w]:
                self.visit(M, w)

    def visit(self, M, v):
        self.marked[v] = True
        # ADAPTACAO 1:
        for w in range(self.V):
            if not self.marked[w]:
                self.pq.insert(Edge(v, w, row[w]))

    def edges(self):
        return self.mst


def build_matrix(points):
    """Matriz de consulta: M[i][j] = distancia euclidiana entre as ilhas i e j."""
    m = len(points)
    M = [[0.0] * m for _ in range(m)]
    for i in range(m):
        xi, yi = points[i]
        for j in range(i + 1, m):
            d = hypot(xi - points[j][0], yi - points[j][1])
            M[i][j] = d
            M[j][i] = d
    return M


def main():
    data = sys.stdin.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    out = []
    for _ in range(n):
        m = int(data[pos]); pos += 1
        points = []
        for _ in range(m):
            points.append((float(data[pos]), float(data[pos + 1])))
            pos += 2
        mst = LazyPrimMST(build_matrix(points))
        out.append("%.6f" % mst.weight)
    print("\n".join(out))


if __name__ == "__main__":
    main()
