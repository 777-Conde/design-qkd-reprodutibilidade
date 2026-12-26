"""Confere se o gráfico 4 (total de TRNs na rede) bate com a equação de TRNs em todas as topologias,
com as três matrizes preenchidas (demanda, SKR e D por enlace), com e sem conversão de comprimento de onda.
Confere também, rota a rota, os canais, os transceptores e os TRNs.
Mostra um resumo por rede. Com --detalhes, mostra também cada cenário.
Uso: python grafico4_matrizes.py [sementes] [--detalhes]   (padrão: 3 sementes)"""
import itertools
import random
import sys

from comum import (LEGENDA, NOMES, carregar_topologia, listar_topologias, matriz_para_objeto,
                   rotas_divergentes, simular, total_grafico4, trns_esperados)


def matriz_por_enlace(nos_ord, enlaces, lo, hi, rng):
    idx = {n: i for i, n in enumerate(nos_ord)}
    m = [[0] * len(nos_ord) for _ in nos_ord]
    for u, v, _ in enlaces:
        m[idx[u]][idx[v]] = m[idx[v]][idx[u]] = rng.randint(lo, hi)
    return m


argumentos = [a for a in sys.argv[1:] if not a.startswith("--")]
detalhes = "--detalhes" in sys.argv[1:]
sementes = int(argumentos[0]) if argumentos else 3
DENSIDADES = (0.3, 1.0)
falhas, resumo, total, total_rotas = [], [], 0, 0
print("Valores da plataforma x equações da dissertação, com D e SKR diferentes em cada enlace")
print("Conferidos: total de TRNs na rede e, em cada rota, canais, transceptores e TRNs")
print(LEGENDA)
if detalhes:
    print("\nCENÁRIOS (total de TRNs na rede: plataforma = equação, quando os dois valores são iguais)")
    print(f"{'Rede':<15}{'Semente':>8}{'Pares':>7}{'Conversão':>11}{'Demandas':>10}{'S: plataf. / eq.':>19}{'B: plataf. / eq.':>19}")
else:
    print(f"\n{'Rede':<15}{'Cenários':>9}{'Rotas':>8}{'Divergências':>14}{'S e B diferentes,':>20}{'S e B diferentes,':>20}")
    print(f"{'':<15}{'':>9}{'':>8}{'das equações':>14}{'30% dos pares':>20}{'todos os pares':>20}")


def linha_resumo(nome, cenarios, rotas, divergencias, dif):
    n = cenarios // len(DENSIDADES)
    return (f"{nome:<15}{cenarios:>9}{rotas:>8}{divergencias:>14}" + "".join(f"{f'{dif[d]} de {n}':>20}" for d in DENSIDADES))


for arq in listar_topologias():
    nos, enlaces = carregar_topologia(arq)
    nos_ord = sorted(nos, key=int)
    n_rede, r_rede, falhas_antes, dif = 0, 0, len(falhas), dict.fromkeys(DENSIDADES, 0)
    for seed, dens, conv in itertools.product(range(sementes), DENSIDADES, (False, True)):
        rng = random.Random(f"{arq}{seed}{dens}{conv}")
        rotas = [(a, b, rng.randint(50, 100)) for a, b in itertools.permutations(nos_ord, 2) if rng.random() < dens]
        m_skr = matriz_para_objeto(matriz_por_enlace(nos_ord, enlaces, 50, 100, rng), nos_ord)
        m_d = matriz_para_objeto(matriz_por_enlace(nos_ord, enlaces, 50, 100, rng), nos_ord)
        res = simular(nos, enlaces, rotas, conversao=conv, matriz_skr=m_skr, matriz_d=m_d)
        totais, linha = [], []
        for h in ("spsr", "blsa"):
            graf = total_grafico4(res[h]["per_link_metrics"])
            esp, esp_enlaces = trns_esperados(res[h]["routes"], enlaces, matriz_d=m_d)
            back = {m["link"]: m["trns"] for m in res[h]["per_link_metrics"]}
            if graf != esp or back != esp_enlaces:
                falhas.append((arq, seed, dens, conv, h, graf, esp))
            for rota in rotas_divergentes(res[h]["routes"], rotas, enlaces, m_skr, m_d):
                falhas.append((arq, seed, dens, conv, h, "rota", rota))
            r_rede += len(res[h]["routes"])
            totais.append(graf)
            linha.append(f"{graf} / {esp}")
        n_rede += 1
        dif[dens] += totais[0] != totais[1]
        if detalhes:
            print(f"{NOMES[arq[:-4]]:<15}{seed:>8}{f'{dens:.0%}':>7}{'sim' if conv else 'não':>11}{len(rotas):>10}"
                  f"{linha[0]:>19}{linha[1]:>19}", flush=True)
    total += n_rede
    total_rotas += r_rede
    resumo.append((NOMES[arq[:-4]], n_rede, r_rede, len(falhas) - falhas_antes, dif))
    if not detalhes:
        print(linha_resumo(*resumo[-1]), flush=True)

soma = {d: sum(r[4][d] for r in resumo) for d in DENSIDADES}
if not detalhes:
    print(linha_resumo("Total", total, total_rotas, len(falhas), soma))
print(f"\nCenários: {total} | Rotas conferidas: {total_rotas} | Divergências entre a plataforma e as equações: {len(falhas)}\n"
      f"Cenários em que S e B têm totais de TRNs diferentes entre si: {sum(soma.values())}")
print("S e B podem ter totais diferentes entre si porque usam enlaces diferentes. Isso não é erro.")
for f in falhas[:10]:
    print("FALHA:", f)
