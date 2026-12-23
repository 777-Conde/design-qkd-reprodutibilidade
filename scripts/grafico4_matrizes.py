"""Confere se o gráfico 4 (total de TRNs na rede) bate com a equação de TRNs em todas as topologias,
com as três matrizes preenchidas (demanda, SKR e D por enlace), com e sem conversão de comprimento de onda.
Uso: python grafico4_matrizes.py [sementes]   (padrão: 3)"""
import itertools
import random
import sys

from comum import (carregar_topologia, listar_topologias, matriz_para_objeto, simular,
                   total_grafico4, trns_esperados)


def matriz_por_enlace(nos_ord, enlaces, lo, hi, rng):
    idx = {n: i for i, n in enumerate(nos_ord)}
    m = [[0] * len(nos_ord) for _ in nos_ord]
    for u, v, _ in enlaces:
        m[idx[u]][idx[v]] = m[idx[v]][idx[u]] = rng.randint(lo, hi)
    return m


sementes = int(sys.argv[1]) if len(sys.argv) > 1 else 3
falhas, diferentes, total = [], 0, 0
print(f"{'Topologia':<12}{'seed':>5}{'dens':>6}{'conv':>6}{'rotas':>7}{'SPSR graf/eq':>15}{'BLSA graf/eq':>15}")
for arq in listar_topologias():
    nos, enlaces = carregar_topologia(arq)
    nos_ord = sorted(nos, key=int)
    for seed, dens, conv in itertools.product(range(sementes), (0.3, 1.0), (False, True)):
        rng = random.Random(f"{arq}{seed}{dens}{conv}")
        rotas = [(a, b, rng.randint(50, 100)) for a, b in itertools.permutations(nos_ord, 2) if rng.random() < dens]
        m_skr = matriz_para_objeto(matriz_por_enlace(nos_ord, enlaces, 50, 100, rng), nos_ord)
        m_d = matriz_para_objeto(matriz_por_enlace(nos_ord, enlaces, 50, 100, rng), nos_ord)
        res = simular(nos, enlaces, rotas, conversao=conv, matriz_skr=m_skr, matriz_d=m_d)
        linha = []
        for h in ("spsr", "blsa"):
            graf = total_grafico4(res[h]["per_link_metrics"])
            esp, esp_enlaces = trns_esperados(res[h]["routes"], enlaces, matriz_d=m_d)
            back = {m["link"]: m["trns"] for m in res[h]["per_link_metrics"]}
            if graf != esp or back != esp_enlaces:
                falhas.append((arq, seed, dens, conv, h, graf, esp))
            linha.append(f"{graf} / {esp}")
        total += 1
        diferentes += linha[0].split(" /")[0] != linha[1].split(" /")[0]
        print(f"{arq[:-4]:<12}{seed:>5}{dens:>6}{str(conv):>6}{len(rotas):>7}{linha[0]:>15}{linha[1]:>15}")

print(f"\nCenarios: {total} | divergencias grafico x equacao: {len(falhas)} | SPSR != BLSA: {diferentes}")
for f in falhas[:10]:
    print("FALHA:", f)
