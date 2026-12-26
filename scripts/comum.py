import math
import os
from pathlib import Path

import requests

# Pacote de reprodutibilidade: por padrão, usa a API publicada da plataforma.
# Para outro endereço (por exemplo, um backend local), defina a variável DESIGNQKD_API.
API = os.environ.get("DESIGNQKD_API", "https://mestrado-backend.vercel.app") + "/api/calculate-demand-matrix"
# As dez topologias de referência usadas na dissertação ficam na pasta "topologias", ao lado dos scripts.
TOPOLOGIAS = Path(__file__).resolve().parent / "topologias"
# Nomes das topologias como na dissertação.
NOMES = {"6nos": "Rede de 6 nós", "Japan": "Japão", "Abilene": "Abilene", "PAN EURO": "Pan European",
         "brazilian": "Brasileira", "Finland": "Finlândia", "Deutsche": "Deutsche",
         "NSFNet": "NSFNet", "EON": "EON", "USANet": "USANet"}
LEGENDA = "S = SPSR-Q (caminho mais curto) | B = BLSA-Q (balanceamento de carga) | S / B = valor de cada uma"


def carregar_topologia(nome):
    """Lê um arquivo da pasta topologias. Retorna (nós, [(u, v, km), ...])."""
    nos, enlaces, secao = [], [], None
    for linha in open(TOPOLOGIAS / nome, encoding="utf-8"):
        linha = linha.strip()
        if not linha or linha.startswith("//"):
            continue
        if linha.startswith("# NODES"):
            secao = "n"; continue
        if linha.startswith("# EDGES"):
            secao = "e"; continue
        p = linha.split()
        if secao == "n" and len(p) >= 3:
            nos.append(p[0])
        elif secao == "e" and len(p) >= 3:
            enlaces.append((p[0], p[1], float(p[2])))
    return nos, enlaces


def listar_topologias():
    return sorted(f.name for f in TOPOLOGIAS.iterdir() if f.suffix == ".txt")


def matriz_para_objeto(matriz, nos_ordenados):
    # Mesma conversão feita pela interface web antes de chamar a API
    obj = {}
    for r, linha in enumerate(matriz):
        for c, valor in enumerate(linha):
            if valor > 0:
                obj["-".join(sorted([nos_ordenados[r], nos_ordenados[c]]))] = valor
    return obj or None


def simular(nos, enlaces, rotas, D=100, skr=50, k=5, conversao=False,
            matriz_skr=None, matriz_d=None, heuristicas=("SPSR", "BLSA")):
    """Chama /api/calculate-demand-matrix. rotas = [(origem, destino, demanda_kbps), ...]."""
    corpo = {
        "nodes": [{"id": n, "label": n} for n in nos],
        "edges": [{"source": u, "target": v, "label": str(w)} for u, v, w in enlaces],
        "routes": [{"start_node": a, "end_node": b, "demand_r": r} for a, b, r in rotas],
        "max_segment_length": 0 if matriz_d else D,
        "taxa_skr": 0 if matriz_skr else skr,
        "skr_matrix": matriz_skr,
        "distance_matrix": matriz_d,
        "wavelength_conversion": conversao,
        "heuristics": list(heuristicas),
        "k_shortest_paths": k,
    }
    try:
        resp = requests.post(API, json=corpo, timeout=3000)
    except requests.exceptions.ConnectionError:
        raise SystemExit(f"Não foi possível conectar à API em {API}. Verifique a internet ou o endereço em DESIGNQKD_API.")
    resp.raise_for_status()
    return resp.json()


def total_grafico4(per_link_metrics):
    # Mesma conta do gráfico "Total de TRNs na Rede" da interface web
    return sum(m.get("trns") or 0 for m in per_link_metrics)


def trns_esperados(rotas_resultado, enlaces, D=100, matriz_d=None):
    """Eq. de TRNs: cada enlace orientado usado conta uma vez, T = ceil(dist/D) - 1."""
    dist = {frozenset((u, v)): w for u, v, w in enlaces}
    usados = {(r["path"][i], r["path"][i + 1]) for r in rotas_resultado for i in range(len(r["path"]) - 1)}
    por_enlace = {}
    for u, v in usados:
        d_max = matriz_d["-".join(sorted([u, v]))] if matriz_d else D
        por_enlace[f"{u}-{v}"] = max(math.ceil(dist[frozenset((u, v))] / d_max) - 1, 0)
    return sum(por_enlace.values()), por_enlace


def rotas_divergentes(rotas_resultado, demandas, enlaces, matriz_skr, matriz_d):
    """Recalcula os canais, os transceptores e os TRNs de cada rota pelas equações da dissertação.
    Canais = ceil(r / menor SKR da rota), transceptores = canais x segmentos, TRNs = segmentos - 1 por enlace.
    Retorna as rotas em que algum valor da API é diferente."""
    dist = {frozenset((u, v)): w for u, v, w in enlaces}
    taxa = {(a, b): r for a, b, r in demandas}
    divergentes = []
    for r in rotas_resultado:
        caminho, api = r["path"], r["allocation"]
        saltos = list(zip(caminho, caminho[1:]))
        chaves = ["-".join(sorted(s)) for s in saltos]
        canais = math.ceil(taxa[caminho[0], caminho[-1]] / min(matriz_skr[c] for c in chaves))
        segmentos = [math.ceil(dist[frozenset(s)] / matriz_d[c]) for s, c in zip(saltos, chaves)]
        esperado = (canais, canais * sum(segmentos), sum(segmentos) - len(segmentos))
        if (api["wavelengths"], api["transceivers"], api["trns"]) != esperado:
            divergentes.append("-".join(caminho))
    return divergentes
