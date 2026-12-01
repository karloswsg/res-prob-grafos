# Marco 2 - Representação e Validação: Island Hopping

## Histórico de Alterações

| Versão | Data       | Descrição da Alteração |
| :------ | :--------- | :--------------------- |
| 1.0     | 24/11/2026 | Criação do documento: representação por lista de adjacência, instância pequena, validação e identificação da família |
| 1.1     | 01/12/2026 | Representação alterada de lista de adjacência para **matriz de consulta**, conforme orientação recebida no acompanhamento; tabela de custos e instância pequena atualizadas; padronização do formato conforme o padrão |

---

## Classe Árvore Geradora Mínima: Problema B (Island Hopping | Kattis)

**Link oficial:** <https://open.kattis.com/problems/islandhopping>

---

## 1. Justificativa da Representação Computacional

A representação adotada é a **matriz de adjacência com as distâncias**, usada como **matriz de consulta**: `M[i][j]` guarda a distância euclidiana entre as ilhas `i` e `j`.

### Propriedades

- a matriz é **simétrica**, porque o grafo é não dirigido;
- a **diagonal é nula**, pois a distância de uma ilha a ela mesma é zero;
- a consulta de uma distância custa `O(1)`;
- como o grafo é completo, **a linha `v` da matriz é a vizinhança de `v`**: percorrer a linha equivale a percorrer todas as pontes que saem da ilha.

### Justificativa

O grafo é completo, com `m(m-1)/2` arestas. A lista de adjacência economiza espaço quando faltam arestas, e aqui não falta nenhuma: ela ocuparia o mesmo espaço assintótico da matriz e ainda exigiria um objeto por aresta em cada extremo. A matriz guarda a mesma informação em uma estrutura mais simples e com acesso direto.

### Alternativas descartadas

| Alternativa | Por que não |
| :--- | :--- |
| Lista de adjacência | sem esparsidade a explorar; mesmo espaço `O(m^2)`, com custo maior de construção |
| Lista de arestas | só seria necessária para ordenar todas as arestas de uma vez, o que o algoritmo escolhido não faz |

### Custo da representação

| Operação | Complexidade | Valor com `m = 750` |
| :--- | :--- | :--- |
| Espaço da matriz | `O(m^2)` | 562.500 valores |
| Construção | `O(m^2)` | 280.875 distâncias calculadas (triângulo superior, espelhado) |
| Consulta de uma distância | `O(1)` | acesso direto |
| Percorrer as pontes de uma ilha | `O(m)` | uma linha de 750 posições |

---

## 2. Representação da Instância Pequena

Instância do Marco 1, com `A = (0,0)`, `B = (0,1)`, `C = (1,0)`.

### Matriz de consulta

|  | A | B | C |
| :--- | :--- | :--- | :--- |
| **A** | 0 | 1.000 | 1.000 |
| **B** | 1.000 | 0 | 1.414 |
| **C** | 1.000 | 1.414 | 0 |

### Decisão sobre cada aresta

| Ponte | Comprimento | Decisão | Motivo |
| :--- | :--- | :--- | :--- |
| A-B | 1.000 | constrói | liga duas partes ainda separadas |
| A-C | 1.000 | constrói | liga duas partes ainda separadas |
| B-C | 1.414 | descarta | B e C já estão ligados através de A |

Total: `1.000 + 1.000 = 2.000`

---

## 3. Validação da Entrada e da Saída Esperada

### Verificações de sanidade

- o número de pontes construídas é sempre `m - 1`; na instância pequena, 2 pontes para 3 ilhas;
- nenhuma ponte construída fecha ciclo;
- se `m = 1`, nenhuma ponte é construída e a saída é `0.000`, caso-limite da restrição `1 <= m`;
- critério de aceitação: `|resultado obtido - resultado esperado| <= 10^-3`.

### Casos de validação

| Instância | Saída esperada |
| :--- | :--- |
| instância pequena (3 ilhas) | `2.000` |
| exemplo do enunciado, caso 2 (10 ilhas) | `168.010157...` |

### Caso de conferência do critério

Instância construída para verificar que o critério não é simplesmente "as pontes mais baratas". Três ilhas próximas e uma distante:

```text
1
4
0.0 0.0
1.0 0.0
0.5 0.8
50.0 0.0
```

Com `A = (0,0)`, `B = (1,0)`, `C = (0.5,0.8)`, `D = (50,0)`:

| Ponte | Comprimento |
| :--- | :--- |
| A-C | 0.943 |
| B-C | 0.943 |
| A-B | 1.000 |
| B-D | 49.000 |
| C-D | 49.506 |
| A-D | 50.000 |

São necessárias 3 pontes. As três mais baratas seriam A-C, B-C e A-B, somando `2.887`, mas elas formam um ciclo entre A, B e C e deixam D isolado. A resposta correta é A-C, B-C e B-D, somando **50.887**.

A ponte A-B é recusada por ligar duas ilhas que já estavam conectadas através de C. O critério é "a aresta mais barata **que conecta algo ainda não conectado**".

### Unicidade

Quando há empate de comprimento, a árvore escolhida pode variar, mas o **custo total é sempre o mesmo**. É isso que torna a saída do problema bem definida.

---

## 4. Identificação Preliminar da Família

O problema pertence à família **árvore geradora mínima**.

- **geradora**, porque a solução precisa alcançar todas as ilhas;
- **árvore**, porque qualquer ponte além das necessárias fecharia ciclo e seria custo sem ganho de conectividade;
- **mínima**, porque o critério de otimização é o comprimento total.

### Famílias descartadas

| Família | Por que não se aplica |
| :--- | :--- |
| Caminho mínimo (Dijkstra, Bellman-Ford) | não existe vértice de origem nem de destino; o objetivo é conectar todas as ilhas, não ir de uma a outra |
| Fluxo máximo (Ford-Fulkerson, Edmonds-Karp) | exige capacidades nas arestas, uma fonte e um sumidouro; aqui as arestas possuem apenas comprimento |

A escolha do algoritmo dentro da família e a sua justificativa estão no [Marco 3](marco-3.md).
