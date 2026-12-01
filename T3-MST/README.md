# Island Hopping (Kattis): Árvore Geradora Mínima com Prim Lazy

**Classe Árvore Geradora Mínima · Problema B** · [open.kattis.com/problems/islandhopping](https://open.kattis.com/problems/islandhopping)

| Integrante | Matrícula |
| :--- | :--- |
| Karlos Eduardo Sousa Pinto | 2320262 |
| Maria Eduarda Coutinho Angelim | 2324319 |

**Linguagem:** Python 3 · **Execução:** `python src/main.py < dados/casos-de-teste.txt`
**Resultado:** `Accepted`, 2,32 s de um limite de 3 s, 5/5 casos (submissão 20957489). Evidência em [`evidencias/accepted.png`](evidencias/accepted.png).

---

## Problema

Até 10 casos de teste, cada um com `m` ilhas (1 ≤ m ≤ 750) dadas por coordenadas reais. Construir pontes que conectem todas as ilhas com o menor comprimento total e imprimir esse comprimento, com tolerância de `10^-3`.

---

## Modelagem

Cada ilha é um vértice e cada ponte possível é uma aresta não dirigida, cujo peso é a distância euclidiana entre as duas ilhas. O grafo é **completo**: `m(m-1)/2` arestas, 280.875 no pior caso. As arestas não vêm na entrada, são deduzidas das coordenadas.

A representação é uma **matriz de consulta** `M[i][j]` com as distâncias. Como o grafo é completo, a linha `v` da matriz é a vizinhança de `v`.

**Família:** árvore geradora mínima. A solução precisa alcançar todas as ilhas, sem ponte redundante e com custo total mínimo.

Formulação e representação em [`acompanhamento/marco-1.md`](acompanhamento/marco-1.md) e [`acompanhamento/marco-2.md`](acompanhamento/marco-2.md).

---

## Algoritmo

**Prim lazy**, tempo **`O(E log E)`** e espaço **`O(E)`**; no grafo completo, `O(m² log m)`.

O algoritmo mantém as ilhas já conectadas em `marked[]` e as pontes candidatas em uma fila de prioridade mínima. A cada passo remove a ponte mais barata: se os dois extremos já estão marcados, a ponte é obsoleta e é descartada; caso contrário é aceita, e a ilha alcançada é visitada, o que a marca e insere na fila as pontes dela para ilhas ainda não marcadas.

A correção vem da propriedade do corte: a aresta mais barata entre as ilhas marcadas e as não marcadas pertence a uma árvore geradora mínima.

Justificativa da escolha, execução manual e complexidade em [`acompanhamento/marco-3.md`](acompanhamento/marco-3.md).

---

## Implementação de referência

Adaptação de `edge.py`, `min_pq.py` e `lazy_prim_mst.py` da **algs4** em Python disponibilizada na disciplina. As três classes estão dentro do `main.py`, que é autocontido.

Foram preservados os atributos `marked`, `pq`, `mst` e `weight`, o laço do `prim`, o teste de descarte e o heap da referência. As alterações são três, marcadas no código com `ADAPTACAO`:

| Alteração | Motivo |
| :--- | :--- |
| o `visit` percorre a linha da matriz de consulta em vez da lista de adjacência | grafo completo, sem esparsidade a explorar |
| o laço para quando a MST atinge `V - 1` arestas | o restante da fila é apenas aresta obsoleta; melhoria indicada no próprio `LazyPrimMST.java` |
| `pop()` no `del_min` em vez de fatiamento | o fatiamento copiava a fila inteira a cada remoção |

Alterações, medições e justificativas detalhadas em [`acompanhamento/marco-4.md`](acompanhamento/marco-4.md).

---

## Testes

| Caso | Saída | O que verifica |
| :--- | :--- | :--- |
| exemplo do Kattis, 3 ilhas | `2.000000` | instância pequena |
| exemplo do Kattis, 10 ilhas | `168.010157` | exemplo oficial |
| cinco ilhas | `13.744338` | instância da execução manual |
| `m = 1` | `0.000000` | caso-limite: nenhuma ponte |
| `m = 2`, cantos opostos | `2828.427125` | extremos do domínio |
| quatro ilhas | `50.886796` | as pontes mais baratas não bastam: formariam ciclo |
| retângulo 3 por 4 | `10.000000` | empates: mais de uma MST, mesmo custo |

Casos em [`dados/casos-de-teste.txt`](dados/casos-de-teste.txt), saídas em [`dados/saida-esperada.txt`](dados/saida-esperada.txt). O script `python src/testes.py` executa esses casos, confere 400 casos aleatórios contra uma segunda implementação e mede o efeito de cada adaptação.

---

## Declaração de uso de IA

O assistente Claude (Anthropic) foi utilizado ao longo do T3.
