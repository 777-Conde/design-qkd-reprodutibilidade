"""Caso K=1 de Ribeiro et al. (2025): topologia Brasileira, 1->12, 100 kbps, D=100 km, SKR=50 kbps.
Referência do ILP: rota 1-2-3-8-12, TRNs 7/4/16/14 (total 41), 2 canais por enlace, 84 transceptores.
O simulador dá 90 transceptores porque conta segmentos por enlace (45 x 2); a Eq. 2.4 da dissertação arredonda a rota inteira."""
from comum import carregar_topologia, simular

ILP = {"rota": "1-2-3-8-12", "trns": {"1-2": 7, "2-3": 4, "3-8": 16, "8-12": 14}, "total_trns": 41, "canais": 2,
       "transceptores": 84}

nos, enlaces = carregar_topologia("brazilian.txt")
res = simular(nos, enlaces, [("1", "12", 100)])

print("Rede Brasileira, uma demanda do nó 1 ao nó 12, 100 kbps, D = 100 km, SKR = 50 kbps por canal")
print("Comparação com a solução ótima do ILP de Ribeiro et al. (2025)\n")
print(f"{'':<22}{'ILP':>14}{'SPSR-Q':>14}{'BLSA-Q':>14}")
colunas, situacao = [], []
for h in ("spsr", "blsa"):
    rota = res[h]["routes"][0]
    trns = {m["link"]: m["trns"] for m in res[h]["per_link_metrics"]}
    canais = {m["wavelengths"] for m in res[h]["per_link_metrics"]}
    caminho = "-".join(rota["path"])
    ok = (caminho == ILP["rota"] and trns == ILP["trns"] and canais == {ILP["canais"]})
    colunas.append((caminho, "/".join(str(t) for t in trns.values()), sum(trns.values()),
                    "/".join(str(c) for c in sorted(canais)), rota["allocation"]["transceivers"]))
    situacao.append("OK" if ok else "DIVERGE")
ilp = (ILP["rota"], "/".join(str(t) for t in ILP["trns"].values()), ILP["total_trns"], ILP["canais"], ILP["transceptores"])
for nome, *valores in zip(("Rota", "TRNs por enlace", "Total de TRNs", "Canais por enlace", "Transceptores"), ilp, *colunas):
    print(f"{nome:<22}" + "".join(f"{v:>14}" for v in valores))
print(f"{'Situação':<22}{'':>14}{situacao[0]:>14}{situacao[1]:>14}")
print("\nOK = rota, TRNs e canais iguais aos do ILP. Os transceptores diferem por convenção: o ILP arredonda")
print("os segmentos da rota inteira (42 x 2) e o Design-QKD arredonda enlace por enlace (45 x 2).")
