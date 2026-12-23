"""Tabela 5.5 da dissertação: SPSR-Q x BLSA-Q nas dez topologias, com CAPEX.
Para cada topologia, N matrizes aleatórias com 30% dos pares ordenados (demandas de 50 a 100 kbps),
D = 100 km, SKR = 50 kbps, K = 5. Semente de cada matriz: "<arquivo>|0.3|<índice>".
CAPEX = C1*Ntransc + C2*Ntrusted + C3*Nopt + C4*|V| (Eq. 2.5), com os custos de Cao et al. (2019).
Médias das N matrizes e dispersão: mínimo e máximo, por matriz, do ΔCAPEX e da redução do pico.
Uso: python capex_topologias.py [N] [--desvio]   (padrão: 10 matrizes por topologia)
Com --desvio, acrescenta ao fim da saída (sem mudar o que vem antes) o desvio padrão amostral:
entre as topologias, da redução do pico e do ΔCAPEX; e, por topologia, de cada métrica nas N matrizes
(tabela do apêndice da dissertação)."""
import itertools
import random
import statistics
import sys

from comum import carregar_topologia, listar_topologias, simular, total_grafico4

C1, C2, C3, C4 = 40_000, 20_000, 8, 30_000
DENSIDADE = 0.3
NOMES = {"6nos": "Rede de 6 nós", "Japan": "Japão", "Abilene": "Abilene", "PAN EURO": "Pan European",
         "brazilian": "Brasileira", "Finland": "Finlândia", "Deutsche": "Deutsche",
         "NSFNet": "NSFNet", "EON": "EON", "USANet": "USANet"}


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
n_matrizes = int(argumentos[0]) if argumentos else 10
conferir_caso_ribeiro()
linhas, n_total = [], 0
# BLSA-Q comparado com SPSR-Q em cada matriz: maior, igual ou menor (contagem explícita dos três casos)
por_matriz = {m: {"maior": 0, "igual": 0, "menor": 0} for m in ("pico", "capex", "transc")}
for arq in listar_topologias():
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
print(f"{n_matrizes} matrizes por topologia, {int(DENSIDADE * 100)}% dos pares\n")
print(f"{'Topologia':<18}{'Dem.':>5}{'TRNs S/B':>12}{'Transc. S/B':>15}{'Pico S/B':>12}{'CAPEX S/B (M)':>18}{'dCAPEX':>9}{'dPico':>8}"
      f"{'dCAPEX min-max':>18}{'dPico min-max':>18}")
red_pico, d_capex, frac = [], [], []
for nome, n_dem, s, b, fx in linhas:
    dc = b["capex"] / s["capex"] - 1
    dp = (s["pico"] - b["pico"]) / s["pico"]
    red_pico.append(dp); d_capex.append(dc); frac += [s["frac_transc"], b["frac_transc"]]
    print(f"{nome:<18}{n_dem:>5}{s['trns']:>6.0f}/{b['trns']:<5.0f}{s['transc']:>7.0f}/{b['transc']:<7.0f}"
          f"{s['pico']:>6.1f}/{b['pico']:<5.1f}{s['capex'] / 1e6:>9.2f}/{b['capex'] / 1e6:<8.2f}{dc:>8.1%}{dp:>8.1%}"
          f"{min(fx['dc']):>9.1%} a {max(fx['dc']):<6.1%}{min(fx['dp']):>9.1%} a {max(fx['dp']):<6.1%}")
print(f"\nReducao media do pico: {media(red_pico):.1%} (min {min(red_pico):.1%}, max {max(red_pico):.1%})")
print(f"Acrescimo medio de CAPEX: {media(d_capex):.1%} (min {min(d_capex):.1%}, max {max(d_capex):.1%})")
por_m = [(v, nome) for nome, _, _, _, fx in linhas for v in fx["dc"]]
print(f"Dispersao por matriz ({n_total}): dCAPEX de {min(por_m)[0]:.1%} ({min(por_m)[1]}) a {max(por_m)[0]:.1%} ({max(por_m)[1]})")
por_m = [(v, nome) for nome, _, _, _, fx in linhas for v in fx["dp"]]
print(f"Dispersao por matriz ({n_total}): reducao do pico de {min(por_m)[0]:.1%} ({min(por_m)[1]}) a {max(por_m)[0]:.1%} ({max(por_m)[1]})")
print(f"Fracao dos transceptores no CAPEX: {min(frac):.1%} a {max(frac):.1%}")
print(f"Por matriz ({n_total}), BLSA-Q em relacao a SPSR-Q:")
for m, nome in (("pico", "pico de canais"), ("capex", "CAPEX"), ("transc", "transceptores")):
    c = por_matriz[m]
    print(f"  {nome:<15} maior em {c['maior']}, igual em {c['igual']}, menor em {c['menor']}")
print("\nLinhas LaTeX:")
for nome, n_dem, s, b, fx in linhas:
    f = lambda x, d: f"{x:.{d}f}".replace(".", ",")
    dc = b["capex"] / s["capex"] - 1
    print(f"        {nome:<16} & {n_dem:<3} & {f(s['trns'], 0)}/{f(b['trns'], 0)} & {f(s['transc'], 0)}/{f(b['transc'], 0)} & "
          f"{f(s['pico'], 1)}/{f(b['pico'], 1)} & {f(s['capex'] / 1e6, 2)}/{f(b['capex'] / 1e6, 2)} & "
          f"+{f(dc * 100, 1)}\\% ({f(min(fx['dc']) * 100, 1)}--{f(max(fx['dc']) * 100, 1)}) \\\\")

if com_desvio:
    print(f"\nDesvio padrao amostral entre as {len(linhas)} topologias:")
    print(f"  reducao do pico: media {media(red_pico):.1%}, desvio {statistics.stdev(red_pico):.1%}")
    print(f"  acrescimo de CAPEX: media {media(d_capex):.1%}, desvio {statistics.stdev(d_capex):.1%}")
    print(f"\nPor topologia, media e desvio padrao amostral nas {n_matrizes} matrizes (S = SPSR-Q, B = BLSA-Q):")
    print("Linhas LaTeX (apendice):")
    f = lambda x, d: f"{x:.{d}f}".replace(".", ",")
    md = lambda h, dp, k, d, esc=1: f"{f(h[k] / esc, d)} $\\pm$ {f(dp[k] / esc, d)}"
    for nome, n_dem, s, b, fx in linhas:
        ds, db = fx["desvio"]["spsr"], fx["desvio"]["blsa"]
        print(f"        {nome:<16} & S & {md(s, ds, 'trns', 1)} & {md(s, ds, 'transc', 1)} & {md(s, ds, 'pico', 1)} & "
              f"{md(s, ds, 'capex', 2, 1e6)} & \\multirow{{2}}{{*}}{{{f(media(fx['dc']) * 100, 1)} $\\pm$ {f(statistics.stdev(fx['dc']) * 100, 1)}}} & "
              f"\\multirow{{2}}{{*}}{{{f(media(fx['dp']) * 100, 1)} $\\pm$ {f(statistics.stdev(fx['dp']) * 100, 1)}}} \\\\")
        print(f"        {'':<16} & B & {md(b, db, 'trns', 1)} & {md(b, db, 'transc', 1)} & {md(b, db, 'pico', 1)} & "
              f"{md(b, db, 'capex', 2, 1e6)} & & \\\\")
