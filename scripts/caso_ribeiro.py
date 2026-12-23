"""Caso K=1 de Ribeiro et al. (2025): topologia Brasileira, 1->12, 100 kbps, D=100 km, SKR=50 kbps.
Referência do ILP: rota 1-2-3-8-12, TRNs 7/4/16/14 (total 41), 2 canais por enlace, 84 transceptores.
O simulador dá 90 transceptores porque conta segmentos por enlace (45 x 2); a Eq. 2.4 da dissertação arredonda a rota inteira."""
from comum import carregar_topologia, simular

ILP = {"rota": "1-2-3-8-12", "trns": {"1-2": 7, "2-3": 4, "3-8": 16, "8-12": 14}, "total_trns": 41, "canais": 2}

nos, enlaces = carregar_topologia("brazilian.txt")
res = simular(nos, enlaces, [("1", "12", 100)])

for h in ("spsr", "blsa"):
    rota = res[h]["routes"][0]
    trns = {m["link"]: m["trns"] for m in res[h]["per_link_metrics"]}
    canais = {m["wavelengths"] for m in res[h]["per_link_metrics"]}
    ok = ("-".join(rota["path"]) == ILP["rota"] and trns == ILP["trns"] and canais == {ILP["canais"]})
    print(f"{h.upper()}: rota {'-'.join(rota['path'])} ({rota['distance']:.0f} km) | TRNs {trns} "
          f"| total {sum(trns.values())} | canais {canais} | transceptores {rota['allocation']['transceivers']} "
          f"| {'OK' if ok else 'DIVERGE do ILP'}")
