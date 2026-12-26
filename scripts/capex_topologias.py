"""Tabela 5.5 da dissertação: SPSR-Q x BLSA-Q nas dez topologias, com CAPEX.
Para cada topologia, N matrizes aleatórias com 30% dos pares ordenados (demandas de 50 a 100 kbps),
D = 100 km, SKR = 50 kbps, K = 5. Semente de cada matriz: "<arquivo>|0.3|<índice>".
CAPEX = C1*Ntransc + C2*Ntrusted + C3*Nopt + C4*|V| (Eq. 2.5), com os custos de Cao et al. (2019).
Médias das N matrizes e dispersão: mínimo e máximo, por matriz, do ΔCAPEX e da redução do pico.
Uso: python capex_topologias.py [N] [--desvio] [--latex]   (padrão: 10 matrizes por topologia)
Com --desvio, mostra o desvio padrão amostral no lugar das médias: entre as topologias, da redução do pico
e do ΔCAPEX; e, por topologia, de cada métrica nas N matrizes (Tabela C.1 da dissertação).
Com --latex, acrescenta ao fim as linhas da tabela correspondente em LaTeX."""
import itertools
import random
import statistics
import sys

from comum import LEGENDA, NOMES, carregar_topologia, listar_topologias, simular, total_grafico4

C1, C2, C3, C4 = 40_000, 20_000, 8, 30_000
DENSIDADE = 0.3


def metricas(h, dist, n_nos):
    links = h["per_link_metrics"]
    trns = total_grafico4(links)
    transc = h["total_transceivers_N_transc"]
    n_opt = sum(dist[frozenset(m["link"].split("-"))] * m["wavelengths"] for m in links)
    capex = C1 * transc + C2 * trns + C3 * n_opt + C4 * n_nos
    return {"trns": trns, "transc": transc, "pico": max(m["wavelengths"] for m in links),
            "capex": capex, "frac_transc": C1 * transc / capex}


def conferir_caso_ribeiro():
    nos, enlaces = carregar_topologia("brazilian.txt")
    dist = {frozenset((u, v)): w for u, v, w in enlaces}
    m = metricas(simular(nos, enlaces, [("1", "12", 100)])["spsr"], dist, len(nos))
    assert m["capex"] == 4_847_456, m  # Tabela 5.2 (Design-QKD)


def media(v):
    return sum(v) / len(v)


argumentos = [a for a in sys.argv[1:] if not a.startswith("--")]
com_desvio = "--desvio" in sys.argv[1:]
com_latex = "--latex" in sys.argv[1:]
n_matrizes = int(argumentos[0]) if argumentos else 10
conferir_caso_ribeiro()
linhas, n_total = [], 0
# BLSA-Q comparado com SPSR-Q em cada matriz: maior, igual ou menor (contagem explícita dos três casos)
por_matriz = {m: {"maior": 0, "igual": 0, "menor": 0} for m in ("pico", "capex", "transc")}
topologias = listar_topologias()
for i_rede, arq in enumerate(topologias, 1):
    # andamento na saída de erro, para não entrar no resultado quando ele é salvo em arquivo
    print(f"Calculando {i_rede} de {len(topologias)}: {NOMES[arq[:-4]]}", file=sys.stderr, flush=True)
    nos, enlaces = carregar_topologia(arq)
    dist = {frozenset((u, v)): w for u, v, w in enlaces}
    pares = list(itertools.permutations(sorted(nos, key=int), 2))
    n_dem = int(len(pares) * DENSIDADE)
    res = {"spsr": [], "blsa": []}
    faixa = {"dc": [], "dp": []}  # dispersão: ΔCAPEX e redução do pico de cada matriz
    for i in range(n_matrizes):
        rng = random.Random(f"{arq}|{DENSIDADE}|{i}")
        rotas = [(a, b, rng.randint(50, 100)) for a, b in rng.sample(pares, n_dem)]
        r = simular(nos, enlaces, rotas)
        s, b = metricas(r["spsr"], dist, len(nos)), metricas(r["blsa"], dist, len(nos))
        res["spsr"].append(s); res["blsa"].append(b)
        faixa["dc"].append(b["capex"] / s["capex"] - 1)
        faixa["dp"].append((s["pico"] - b["pico"]) / s["pico"])
        n_total += 1
        for m in por_matriz:
            caso = "maior" if b[m] > s[m] else "igual" if b[m] == s[m] else "menor"
            por_matriz[m][caso] += 1
    med = {h: {k: media([m[k] for m in res[h]]) for k in res[h][0]} for h in res}
    if com_desvio:
        dp_h = {h: {k: statistics.stdev([m[k] for m in res[h]]) for k in res[h][0]} for h in res}
        faixa["desvio"] = dp_h
    linhas.append((NOMES[arq[:-4]], n_dem, med["spsr"], med["blsa"], faixa))

linhas.sort(key=lambda l: (l[1], l[0]))
red_pico, d_capex, frac = [], [], []
for nome, n_dem, s, b, fx in linhas:
    d_capex.append(b["capex"] / s["capex"] - 1)
    red_pico.append((s["pico"] - b["pico"]) / s["pico"])
    frac += [s["frac_transc"], b["frac_transc"]]


def par(x, y, casas):
    return f"{x:.{casas}f} / {y:.{casas}f}"


def mostrar_medias():
    print(f"{n_matrizes} matrizes de demanda por rede, com {int(DENSIDADE * 100)}% dos pares de nós\n{LEGENDA}")
    print("\n1. RECURSOS (médias)")
    print(f"{'Rede':<15}{'Demandas':>9}{'TRNs S / B':>16}{'Transceptores S / B':>22}{'Pico de canais S / B':>23}")
    for nome, n_dem, s, b, _ in linhas:
        print(f"{nome:<15}{n_dem:>9}{par(s['trns'], b['trns'], 0):>16}{par(s['transc'], b['transc'], 0):>22}"
              f"{par(s['pico'], b['pico'], 1):>23}")
    print("Pico de canais: número de canais no enlace mais carregado da rede.")
    print("\n2. CUSTO E GANHO DA BLSA-Q EM RELAÇÃO À SPSR-Q")
    print(f"{'Rede':<15}{'CAPEX S / B (US$ mi)':>22}{'Aumento do CAPEX':>19}{'Redução do pico':>18}")
    for (nome, _, s, b, _), dc, dp in zip(linhas, d_capex, red_pico):
        print(f"{nome:<15}{par(s['capex'] / 1e6, b['capex'] / 1e6, 2):>22}{dc:>19.1%}{dp:>18.1%}")
    print("\n3. VARIAÇÃO ENTRE AS MATRIZES (menor e maior valor)")
    print(f"{'Rede':<15}{'Aumento do CAPEX':>22}{'Redução do pico':>22}")
    for nome, _, _, _, fx in linhas:
        faixas = [f"{min(v):.1%} a {max(v):.1%}" for v in (fx["dc"], fx["dp"])]
        print(f"{nome:<15}{faixas[0]:>22}{faixas[1]:>22}")
    print("Redução negativa significa que o pico aumentou com a BLSA-Q.")
    print("\n4. RESUMO")
    print(f"Redução média do pico: {media(red_pico):.1%} (de {min(red_pico):.1%} a {max(red_pico):.1%} entre as redes)")
    print(f"Aumento médio do CAPEX: {media(d_capex):.1%} (de {min(d_capex):.1%} a {max(d_capex):.1%} entre as redes)")
    print(f"Parte dos transceptores no CAPEX: {min(frac):.1%} a {max(frac):.1%}")
    print(f"Nas {n_total} matrizes, uma a uma, a BLSA-Q em relação à SPSR-Q teve:")
    for m, nome in (("pico", "pico de canais"), ("capex", "CAPEX"), ("transc", "transceptores")):
        c = por_matriz[m]
        print(f"  {nome:<15} maior em {c['maior']}, igual em {c['igual']}, menor em {c['menor']}")


def mostrar_desvio():
    mm = lambda h, dp, k, casas, esc=1: f"{h[k] / esc:.{casas}f} ± {dp[k] / esc:.{casas}f}"
    pct = lambda v: f"{media(v) * 100:.1f} ± {statistics.stdev(v) * 100:.1f}"
    print(f"Média ± desvio padrão amostral, {n_matrizes} matrizes por rede, com {int(DENSIDADE * 100)}% dos pares de nós")
    print("S = SPSR-Q (caminho mais curto) | B = BLSA-Q (balanceamento de carga)")
    print("\n1. POR REDE, NAS MATRIZES DE DEMANDA")
    print(f"{'Rede':<15}{'':>2}{'TRNs':>15}{'Transceptores':>18}{'Pico de canais':>16}{'CAPEX (US$ mi)':>17}")
    for nome, _, s, b, fx in linhas:
        for rotulo, letra, h, dp in ((nome, "S", s, fx["desvio"]["spsr"]), ("", "B", b, fx["desvio"]["blsa"])):
            print(f"{rotulo:<15}{letra:>2}{mm(h, dp, 'trns', 1):>15}{mm(h, dp, 'transc', 1):>18}"
                  f"{mm(h, dp, 'pico', 1):>16}{mm(h, dp, 'capex', 2, 1e6):>17}")
    print("\n2. EFEITO DA BLSA-Q, CALCULADO MATRIZ A MATRIZ (%)")
    print(f"{'Rede':<15}{'Aumento do CAPEX':>20}{'Redução do pico':>20}")
    for nome, _, _, _, fx in linhas:
        print(f"{nome:<15}{pct(fx['dc']):>20}{pct(fx['dp']):>20}")
    print("Aqui o percentual é calculado em cada matriz e depois se tira a média. Por isso, os valores podem")
    print("diferir um pouco dos da saída sem --desvio, em que ele é calculado sobre as médias.")
    print(f"\n3. ENTRE AS {len(linhas)} REDES (percentuais calculados sobre as médias; desvio em pontos percentuais)")
    print(f"Redução do pico: média {media(red_pico) * 100:.1f}%, desvio {statistics.stdev(red_pico) * 100:.1f}")
    print(f"Aumento do CAPEX: média {media(d_capex) * 100:.1f}%, desvio {statistics.stdev(d_capex) * 100:.1f}")


def mostrar_latex():
    f = lambda x, d: f"{x:.{d}f}".replace(".", ",")
    print("\nLinhas em LaTeX:")
    if not com_desvio:
        for (nome, n_dem, s, b, fx), dc in zip(linhas, d_capex):
            print(f"        {nome:<16} & {n_dem:<3} & {f(s['trns'], 0)}/{f(b['trns'], 0)} & {f(s['transc'], 0)}/{f(b['transc'], 0)} & "
                  f"{f(s['pico'], 1)}/{f(b['pico'], 1)} & {f(s['capex'] / 1e6, 2)}/{f(b['capex'] / 1e6, 2)} & "
                  f"+{f(dc * 100, 1)}\\% ({f(min(fx['dc']) * 100, 1)}--{f(max(fx['dc']) * 100, 1)}) \\\\")
        return
    md = lambda h, dp, k, d, esc=1: f"{f(h[k] / esc, d)} $\\pm$ {f(dp[k] / esc, d)}"
    for nome, n_dem, s, b, fx in linhas:
        ds, db = fx["desvio"]["spsr"], fx["desvio"]["blsa"]
        print(f"        {nome:<16} & S & {md(s, ds, 'trns', 1)} & {md(s, ds, 'transc', 1)} & {md(s, ds, 'pico', 1)} & "
              f"{md(s, ds, 'capex', 2, 1e6)} & \\multirow{{2}}{{*}}{{{f(media(fx['dc']) * 100, 1)} $\\pm$ {f(statistics.stdev(fx['dc']) * 100, 1)}}} & "
              f"\\multirow{{2}}{{*}}{{{f(media(fx['dp']) * 100, 1)} $\\pm$ {f(statistics.stdev(fx['dp']) * 100, 1)}}} \\\\")
        print(f"        {'':<16} & B & {md(b, db, 'trns', 1)} & {md(b, db, 'transc', 1)} & {md(b, db, 'pico', 1)} & "
              f"{md(b, db, 'capex', 2, 1e6)} & & \\\\")


if com_desvio:
    mostrar_desvio()
else:
    mostrar_medias()
if com_latex:
    mostrar_latex()
