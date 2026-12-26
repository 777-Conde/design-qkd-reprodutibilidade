"""Compara SPSR-Q e BLSA-Q por topologia e densidade da matriz de demanda.
Topologias do projeto, ou redes sintéticas grandes com --sinteticas (20, 50 e 100 nós).
Colunas: enlaces da rede, rotas desviadas pelo BLSA-Q, TRNs na rede (gráfico 4), soma dos TRNs
das rotas, transceptores, pico de canais WDM num enlace e tempo de resposta de cada heurística
(medido no cliente, uma chamada à API por heurística; Tabelas 5.4 e 5.6 da dissertação).
Com --repeticoes N, cada heurística é chamada N vezes e o tempo informado é a mediana; os resultados
não mudam entre as chamadas (sementes fixas). Por padrão, mede a API publicada; para outra, defina DESIGNQKD_API.
Uso: python spsr_vs_blsa.py [--sinteticas] [--repeticoes N]"""
import itertools
import math
import random
import statistics
import sys
import time

from comum import carregar_topologia, listar_topologias, simular, total_grafico4


def rede_sintetica(n, rng, area=2000, vizinhos_extra=2):
    pts = {str(i + 1): (rng.uniform(0, area), rng.uniform(0, area)) for i in range(n)}
    dist = lambda a, b: round(math.dist(pts[a], pts[b]))
    ids, arestas = list(pts), set()
    na_arvore, resto = {ids[0]}, set(ids[1:])
    while resto:  # árvore geradora mínima garante conectividade
        # conjuntos percorridos em ordem fixa: a ordem de um set de strings muda a cada execução
        # (hash aleatório do Python) e, nos empates, mudaria a rede e as rotas
        a, b = min(((a, b) for a in sorted(na_arvore, key=int) for b in sorted(resto, key=int)),
                   key=lambda e: dist(*e))
        arestas.add(frozenset((a, b))); na_arvore.add(b); resto.remove(b)
    for a in ids:  # vizinhos próximos extras criam caminhos alternativos
        for b in sorted((x for x in ids if x != a), key=lambda x: dist(a, x))[:vizinhos_extra]:
            arestas.add(frozenset((a, b)))
    return ids, sorted(((*sorted(e, key=int), dist(*e)) for e in arestas), key=lambda t: (int(t[0]), int(t[1])))


def metricas(h):
    links = h["per_link_metrics"]
    return (total_grafico4(links), sum(r["allocation"]["trns"] for r in h["routes"]),
            h["total_transceivers_N_transc"], max(m["wavelengths"] for m in links))


rng = random.Random(7)
if "--sinteticas" in sys.argv:
    cenarios = [(f"sint-{n}", *rede_sintetica(n, rng), d) for n, ds in
                [(20, [0.05, 0.3, 1.0]), (50, [0.02, 0.1, 0.3]), (100, [0.01, 0.1, 0.3])] for d in ds]
else:
    cenarios = [(arq[:-4], *carregar_topologia(arq), d) for arq in listar_topologias() for d in (0.3, 1.0)]


REPETICOES = int(sys.argv[sys.argv.index("--repeticoes") + 1]) if "--repeticoes" in sys.argv else 1


def cronometrar(nos, enlaces, rotas, heuristica):
    tempos = []
    for _ in range(REPETICOES):
        inicio = time.perf_counter()
        res = simular(nos, enlaces, rotas, heuristicas=(heuristica,))
        tempos.append(time.perf_counter() - inicio)
    return res[heuristica.lower()], statistics.median(tempos)


print(f"{'Rede':<12}{'Dens':>6}{'Enl.':>6}{'Rotas':>7}{'Desv.':>6} | {'TRN rede S/B':>14}{'Soma rotas S/B':>16}"
      f"{'Transc. S/B':>16}{'Pico WDM S/B':>14}{'Tempo S/B (s)':>16}")
for nome, nos, enlaces, dens in cenarios:
    pares = list(itertools.permutations(nos, 2))
    rotas = [(a, b, rng.randint(50, 100)) for a, b in rng.sample(pares, max(1, int(len(pares) * dens)))]
    res_s, t_s = cronometrar(nos, enlaces, rotas, "SPSR")
    res_b, t_b = cronometrar(nos, enlaces, rotas, "BLSA")
    s, b = metricas(res_s), metricas(res_b)
    rota_s = {(r["start_node"], r["end_node"]): r["path"] for r in res_s["routes"]}
    desv = sum(1 for r in res_b["routes"] if rota_s[(r["start_node"], r["end_node"])] != r["path"])
    col = lambda i: f"{s[i]}/{b[i]}"
    print(f"{nome:<12}{int(dens * 100):>5}%{len(enlaces):>6}{len(rotas):>7}{desv:>6} | {col(0):>14}{col(1):>16}"
          f"{col(2):>16}{col(3):>14}{f'{t_s:.2f}/{t_b:.2f}':>16}", flush=True)
