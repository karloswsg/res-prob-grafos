# Marco 4 - Implementação Final: Island Hopping

## Histórico de Alterações

| Versão | Data       | Descrição da Alteração |
| :------ | :--------- | :--------------------- |
| 1.0     | 01/12/2026 | Criação do documento: adaptação da referência algs4, justificativa das alterações, execução reproduzível, testes, revisão da complexidade e evidência do `Accepted` |

---

## Classe Árvore Geradora Mínima: Problema B (Island Hopping | Kattis)

**Link oficial:** <https://open.kattis.com/problems/islandhopping>
**Solução:** `T3-MST/src/main.py` · **Linguagem:** Python 3
**Resultado:** `Accepted`, 5 de 5 casos de teste, 2,32 s de um limite de 3 s

---

## 1. Visão Geral

A solução está em um único arquivo, `src/main.py`, escrito em Python 3 e
adaptado da implementação de referência **algs4** em Python disponibilizada na
disciplina. O algoritmo é o Prim lazy escolhido no Marco 3, operando sobre a
matriz de consulta.

Fluxo do programa:

1. lê todos os casos de teste da entrada padrão;
2. para cada caso, monta a matriz de consulta com as distâncias entre as ilhas;
3. executa o Prim lazy sobre a matriz;
4. imprime o peso total da árvore geradora mínima.

---

## 2. Correspondência com a Referência

| Arquivo da referência | No `main.py` | Situação |
| :--- | :--- | :--- |
| `algs4/edge.py` | classe `Edge` | idêntica |
| `algs4/min_pq.py` | classe `MinPQ` | idêntica, exceto uma linha do `del_min` (adaptação 3) |
| `algs4/lazy_prim_mst.py` | classe `LazyPrimMST` | mesma estrutura, com as adaptações 1 e 2 |
| não existe | `build_matrix` | nova: constrói a matriz de consulta |
| não existe | `main` | nova: leitura da entrada e impressão da saída |

Permanecem como na referência: os atributos `marked`, `pq`, `mst` e `weight`;
o laço principal do `prim`; o teste de descarte de aresta obsoleta; os métodos
`either()` e `other()` da aresta; e as operações `insert`, `swim` e `sink` do
heap. No código, cada ponto alterado está marcado com o comentário `ADAPTACAO`.

---

## 3. Alterações e Justificativas

As medições desta seção foram feitas com `src/testes.py` em CPython 3.13, em
máquina local. Os valores absolutos variam conforme a máquina; o que importa é
a proporção entre as duas colunas.

### Adaptação 1: matriz de consulta no lugar do `EdgeWeightedGraph`

Referência:

```python
def visit(self, g, v):
    self.marked[v] = True
    for e in g.adj[v]:
        if not self.marked[e.other(v)]:
            self.pq.insert(e)
```

Adaptado:

```python
def visit(self, M, v):
    self.marked[v] = True
    row = M[v]
    for w in range(self.V):
        if not self.marked[w]:
            self.pq.insert(Edge(v, w, row[w]))
```

O construtor passa a receber a matriz `M` em vez de um `EdgeWeightedGraph`, e o
`visit` percorre a linha `v` da matriz em vez da lista de adjacência de `v`.
Como o grafo é completo, toda ilha `w` é vizinha de `v`, e o objeto `Edge` é
criado apenas no momento em que a ponte entra na fila.

Justificativa: em um grafo completo a lista de adjacência não economiza nada, e
a referência a implementa com listas encadeadas, criando dois nós por aresta.

| Montagem do grafo com 750 ilhas | Tempo |
| :--- | :--- |
| lista de adjacência, como na referência | 0,79 s |
| matriz de consulta | 0,04 s |

### Adaptação 2: parada quando a MST atinge `V - 1` arestas

Referência:

```python
while not self.pq.is_empty():
```

Adaptado:

```python
while not self.pq.is_empty() and len(self.mst) < self.V - 1:
```

A referência só encerra quando a fila esvazia, removendo e descartando uma a
uma todas as arestas obsoletas que restaram. Uma árvore geradora tem exatamente
`V - 1` arestas, então, a partir desse ponto, tudo o que sobra na fila é
obsoleto. A própria implementação de referência em Java registra essa melhoria
em comentário no `LazyPrimMST.java`: *"better to stop when mst has V-1 edges"*.

O resultado não se altera, apenas deixa de ser feito trabalho sem efeito.

| Prim lazy com 750 ilhas | Remoções da fila | Tempo |
| :--- | :--- | :--- |
| sem a parada, como na referência | 280.875 | 2,70 s |
| com a parada em `V - 1` | interrompidas na 749ª aresta aceita | 0,83 s |

### Adaptação 3: remoção em `O(1)` do último elemento no `del_min`

Referência:

```python
self.pq = self.pq[:-1]
```

Adaptado:

```python
self.pq.pop()
```

Depois de trocar a raiz com o último elemento, a referência elimina o último
com um fatiamento, que **cria uma cópia da fila inteira** a cada remoção. Isso
torna cada `del_min` linear no tamanho da fila, em vez de logarítmico. O método
`pop()` remove o último elemento em tempo constante e preserva exatamente o
mesmo comportamento do heap.

| Prim lazy com 300 ilhas, fila esvaziada até o fim | Tempo |
| :--- | :--- |
| `del_min` com cópia da fila, como na referência | 5,08 s |
| `del_min` com `pop()` | 0,26 s |

---

## 4. Partes Novas

### `build_matrix(points)`

Constrói a matriz de consulta `m x m`. Calcula cada distância uma única vez, no
triângulo superior, e espelha o valor, pois a matriz é simétrica. A diagonal
permanece zero.

### `main()`

- lê a entrada inteira de uma vez com `sys.stdin.read().split()` e percorre os
  valores com um índice, o que evita o custo de milhares de chamadas de leitura
  de linha;
- para cada caso, lê `m` e as `m` coordenadas, monta a matriz e executa o
  `LazyPrimMST`;
- imprime o peso com 6 casas decimais. O enunciado aceita erro absoluto e
  relativo de até `10^-3`, então a precisão é mais que suficiente.

---

## 5. Dependências

- **Dependências diretas:** `Edge`, `MinPQ` e `LazyPrimMST` estão dentro do
  próprio `main.py`, de modo que o arquivo é autocontido e é exatamente o que
  foi submetido ao Kattis.
- **Biblioteca padrão utilizada:** `sys` (leitura da entrada), `math.hypot`
  (distância euclidiana) e `collections.deque` (coleção das arestas da MST,
  como na referência).
- **Nenhuma biblioteca externa** é utilizada, e nenhuma função pronta resolve
  árvore geradora mínima ou fila de prioridade: o heap é o da referência.

---

## 6. Execução Reproduzível

A partir da pasta do trabalho:

```bash
python src/main.py < dados/casos-de-teste.txt
```

Saída esperada, registrada em `dados/saida-esperada.txt`:

```
2.000000
168.010157
13.744338
0.000000
2828.427125
50.886796
10.000000
```

Para executar os testes e as medições:

```bash
python src/testes.py
```

No PowerShell, a primeira execução é feita com
`Get-Content dados/casos-de-teste.txt | python src/main.py`.

---

## 7. Testes

### Casos fixos

| Caso | Ilhas | O que verifica | Origem do valor esperado | Esperado | Obtido |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 3 | exemplo do enunciado e instância pequena do Marco 1 | enunciado do Kattis | 2.000 | 2.000000 |
| 2 | 10 | exemplo do enunciado | enunciado do Kattis | 168.010157 | 168.010157 |
| 3 | 5 | instância da execução manual do Marco 3 | execução manual | 13.744 | 13.744338 |
| 4 | 1 | caso-limite `m = 1`: nenhuma ponte | definição: árvore vazia | 0 | 0.000000 |
| 5 | 2 | caso-limite `m = 2` nos cantos opostos do domínio | diagonal: `raiz(2000^2 + 2000^2)` | 2828.427125 | 2828.427125 |
| 6 | 4 | critério: as 3 pontes mais baratas formam ciclo e isolam uma ilha | cálculo manual: `0.943398 x 2 + 49` | 50.886796 | 50.886796 |
| 7 | 4 | empates: retângulo 3 por 4, com duas MSTs de mesmo custo | cálculo manual: `3 + 3 + 4` | 10.000 | 10.000000 |

### Casos de impossibilidade

Não se aplicam. O grafo é completo, logo sempre conexo, e sempre existe árvore
geradora. O único caso degenerado é `m = 1`, coberto pelo caso 4.

### Conferência cruzada

O `testes.py` compara o Prim lazy com uma segunda implementação independente
(Prim denso `O(V^2)`, sem fila de prioridade) em 400 casos aleatórios de 1 a 40
ilhas. Cerca de 30% dos casos usam coordenadas inteiras pequenas, o que produz
muitas distâncias empatadas. Além do peso, é conferido que a MST tem `m - 1`
arestas.

Resultado: **0 divergências**.

### Diagnóstico

Nenhuma divergência de resultado foi encontrada na versão final. Os problemas
identificados durante a adaptação foram de desempenho, não de corretude, e
estão documentados nas adaptações 2 e 3.

---

## 8. Revisão da Complexidade

A análise do Marco 3 se mantém.

| Medida | Complexidade | Pior caso, `m = 750` |
| :--- | :--- | :--- |
| Construção da matriz | `O(m^2)` | 280.875 distâncias |
| Inserções na fila | `E`, cada uma `O(log E)` | 280.875 |
| Remoções da fila | no máximo `E`, cada uma `O(log E)` | reduzidas pela parada em `V - 1` |
| Tempo total | `O(E log E) = O(m^2 log m)` | |
| Espaço | `O(m^2)` para a matriz e `O(E)` para a fila | 562.500 valores e até 280.875 arestas |

Observações:

- a parada antecipada reduz o número de remoções, mas **não altera a ordem de
  complexidade**: as `E` inserções continuam sendo feitas, pois são próprias da
  versão lazy, e dominam o custo;
- a adaptação 3 é a que restaura a complexidade prevista: com a cópia da fila,
  cada remoção custava `O(E)`;
- tempo medido: o pior caso do enunciado (10 casos de 750 ilhas) levou 6,69 s
  em CPython local. No Kattis, onde as submissões em Python 3 são executadas
  com o interpretador PyPy, o maior tempo entre os casos de teste foi 2,32 s.

---

## 9. Submissão

| Item | Valor |
| :--- | :--- |
| Plataforma | Kattis |
| Problema | Island Hopping |
| Submissão | 20957489 |
| Linguagem | Python 3 |
| Veredito | `Accepted` |
| Casos de teste | 5 de 5 |
| Tempo | 2,32 s (limite de 3 s) |

Evidência: `evidencias/accepted.png`.
