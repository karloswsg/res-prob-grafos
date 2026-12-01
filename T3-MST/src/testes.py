"""
Testes e medicoes do Island Hopping (Prim lazy com matriz de consulta).
Uso, a partir da raiz do trabalho:
    python src/testes.py

Parte 1: executa o main.py sobre dados/casos-de-teste.txt e compara com
         dados/saida-esperada.txt (tolerancia de 10^-3, a mesma do enunciado).
Parte 2: confere o Prim lazy contra uma segunda implementacao independente
         (Prim denso O(V^2), sem fila) em casos aleatorios.
Parte 3: mede o efeito de cada adaptacao feita sobre a referencia algs4.
"""
import os
import random
import subprocess
import sys
import time
from math import hypot

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from main import Edge, MinPQ, LazyPrimMST, build_matrix


# ---------------------------------------------------------------- apoio
def gerar_ilhas(m, rnd, grade=False):
    """m pontos distintos; com grade=True as coordenadas sao inteiras pequenas,
    o que produz muitas distancias empatadas."""
    pts = set()
    while len(pts) < m:
        if grade:
            pts.add((float(rnd.randint(-5, 5)), float(rnd.randint(-5, 5))))
        else:
            pts.add((round(rnd.uniform(-1000, 1000), 3), round(rnd.uniform(-1000, 1000), 3)))
    return list(pts)


def prim_denso(pts):
    """Implementacao independente, usada apenas para conferir resultados."""
    m = len(pts)
    dist = [float("inf")] * m
    dentro = [False] * m
    dist[0] = 0.0
    total = 0.0
    for _ in range(m):
        v = -1
        for i in range(m):
            if not dentro[i] and (v == -1 or dist[i] < dist[v]):
                v = i
        dentro[v] = True
        total += dist[v]
        for w in range(m):
            if not dentro[w]:
                d = hypot(pts[v][0] - pts[w][0], pts[v][1] - pts[w][1])
                if d < dist[w]:
                    dist[w] = d
    return total


class MinPQCopia(MinPQ):
    """del_min como na referencia algs4/min_pq.py: copia a fila a cada remocao."""

    def del_min(self):
        m = self.pq[0]
        self.pq[0], self.pq[-1] = self.pq[-1], self.pq[0]
        self.pq = self.pq[:-1]
        self.sink(0)
        return m


class LazyPrimSemParada(LazyPrimMST):
    """prim() como na referencia: so para quando a fila esvazia."""
    fila = MinPQ

    def __init__(self, M):
        self.removidas = 0
        self.V = len(M)
        self.marked = [False for _ in range(self.V)]
        self.pq = self.fila()
        self.mst = []
        self.weight = 0.0
        self.prim(M, 0)

    def prim(self, M, s):
        self.visit(M, s)
        while not self.pq.is_empty():
            e = self.pq.del_min()
            self.removidas += 1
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


class LazyPrimSemParadaCopia(LazyPrimSemParada):
    fila = MinPQCopia


class Node:
    def __init__(self, item, nxt):
        self.item = item
        self.next = nxt


class Bag:
    """Como em algs4/bag.py: lista encadeada."""

    def __init__(self):
        self.first = None
        self.n = 0

    def add(self, item):
        self.first = Node(item, self.first)
        self.n += 1


def montar_lista_adjacencia(pts):
    """Como em algs4/edge_weighted_graph.py: cada aresta entra nos dois extremos."""
    m = len(pts)
    adj = [Bag() for _ in range(m)]
    for i in range(m):
        for j in range(i + 1, m):
            e = Edge(i, j, hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]))
            adj[i].add(e)
            adj[j].add(e)
    return adj


def cronometro(f, *args):
    t = time.perf_counter()
    r = f(*args)
    return r, time.perf_counter() - t


# ---------------------------------------------------------------- parte 1
def casos_fixos():
    print("PARTE 1: casos fixos (dados/casos-de-teste.txt)")
    entrada = os.path.join(RAIZ, "dados", "casos-de-teste.txt")
    esperado = open(os.path.join(RAIZ, "dados", "saida-esperada.txt")).read().split()
    with open(entrada) as f:
        obtido = subprocess.run([sys.executable, os.path.join(AQUI, "main.py")],
                                stdin=f, capture_output=True, text=True).stdout.split()
    nomes = ["exemplo do Kattis, 3 ilhas", "exemplo do Kattis, 10 ilhas", "cinco ilhas (execucao manual)",
             "limite m = 1", "limite m = 2, cantos opostos", "quatro ilhas (criterio)", "retangulo com empates"]
    ok = len(obtido) == len(esperado)
    for nome, o, e in zip(nomes, obtido, esperado):
        certo = abs(float(o) - float(e)) <= 1e-3
        ok = ok and certo
        print("  %-32s obtido %14s  esperado %14s  %s" % (nome, o, e, "OK" if certo else "DIVERGE"))
    print("  resultado:", "todos conferem" if ok else "HA DIVERGENCIA")


# ---------------------------------------------------------------- parte 2
def conferencia_cruzada(casos=400):
    print("\nPARTE 2: conferencia cruzada com Prim denso em %d casos aleatorios" % casos)
    rnd = random.Random(2026)
    divergencias = 0
    for _ in range(casos):
        pts = gerar_ilhas(rnd.randint(1, 40), rnd, grade=rnd.random() < 0.3)
        mst = LazyPrimMST(build_matrix(pts))
        if abs(mst.weight - prim_denso(pts)) > 1e-6 or len(mst.mst) != len(pts) - 1:
            divergencias += 1
    print("  divergencias:", divergencias)


# ---------------------------------------------------------------- parte 3
def medicoes():
    print("\nPARTE 3: efeito de cada adaptacao")
    rnd = random.Random(7)
    grande = gerar_ilhas(750, rnd)
    medio = gerar_ilhas(300, rnd)

    _, t_lista = cronometro(montar_lista_adjacencia, grande)
    M, t_matriz = cronometro(build_matrix, grande)
    print("  1. montar o grafo, 750 ilhas:      lista de adjacencia %.2f s | matriz de consulta %.2f s"
          % (t_lista, t_matriz))

    sem, t_sem = cronometro(LazyPrimSemParada, M)
    com, t_com = cronometro(LazyPrimMST, M)
    print("  2. parada em V-1, 750 ilhas:       sem parada %.2f s (%d remocoes) | com parada %.2f s"
          % (t_sem, sem.removidas, t_com))
    print("     arestas inseridas na fila: %d | arestas na MST: %d" % (750 * 749 // 2, len(com.mst)))

    Mm = build_matrix(medio)
    _, t_copia = cronometro(LazyPrimSemParadaCopia, Mm)
    _, t_pop = cronometro(LazyPrimSemParada, Mm)
    print("  3. del_min, 300 ilhas, fila esvaziada: copia da fila %.2f s | pop() %.2f s" % (t_copia, t_pop))

    casos = [gerar_ilhas(750, rnd) for _ in range(10)]
    t = time.perf_counter()
    for pts in casos:
        LazyPrimMST(build_matrix(pts))
    print("  pior caso do enunciado (10 casos de 750 ilhas), versao final: %.2f s neste interpretador"
          % (time.perf_counter() - t))


if __name__ == "__main__":
    print("interpretador:", sys.version.split()[0], sys.implementation.name)
    casos_fixos()
    conferencia_cruzada()
    medicoes()
