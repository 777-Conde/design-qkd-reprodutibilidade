# Design-QKD – pacote de reprodutibilidade

Scripts que reproduzem os resultados do Capítulo 5 da dissertação de mestrado **"Design-QKD: Software para Planejamento e Análise de Redes QKD sobre Infraestrutura Óptica"** (PGCC/UEFS, 2027), de Jaidan Lessa Oliveira. Ver o Apêndice B da dissertação.

Os scripts **não contêm o código da plataforma**. Cada um monta os cenários (topologia, demandas, parâmetros D e SKR, com sementes aleatórias fixas) e envia à API pública do Design-QKD o mesmo pedido que a interface web envia ao clicar em "Calcular". Em seguida, recalcula as métricas a partir da resposta.

Como as sementes são fixas, os resultados numéricos (rotas, TRNs, canais, transceptores e CAPEX) são **idênticos** aos da dissertação. Só os tempos variam, porque dependem do computador, da internet e da carga do servidor.

- Plataforma: https://designqkd.com
- API usada por padrão: https://mestrado-backend.vercel.app (versão do backend: `0a67456`, de 02/12/2026)

## Conteúdo

| Arquivo | O que reproduz |
|---|---|
| `scripts/caso_ribeiro.py` | Tabelas 5.1 e 5.2 (validação contra o ILP de Ribeiro et al.) |
| `scripts/grafico4_matrizes.py` | Seção 5.2 e Tabela 5.3 (120 simulações de consistência) |
| `scripts/capex_topologias.py` | Tabela 5.5 (100 matrizes: TRNs, transceptores, pico e CAPEX). Com `--desvio`, também o Apêndice C |
| `scripts/spsr_vs_blsa.py` | Seções 5.3, 5.4 e 5.5 (casos individuais, exemplos de matrizes e tempos). Com `--sinteticas`, também as Tabelas 5.4 e 5.6 (redes de 20, 50 e 100 nós) |
| `scripts/comum.py` | Funções comuns (leitura das topologias e chamada à API) |
| `scripts/topologias/` | As 10 topologias de referência (as mesmas da plataforma) |
| `resultados_esperados/` | Saídas obtidas em 02/12/2026 com a API publicada (a de `--desvio`, em 03/12) |

## Requisitos

- Python 3.9 ou mais recente
- a biblioteca `requests` (`pip install -r requirements.txt`)
- acesso à internet

## Como rodar

```bash
cd scripts
python caso_ribeiro.py                 # ~10 s   Tabelas 5.1 e 5.2
python capex_topologias.py             # ~1 min  Tabela 5.5
python capex_topologias.py --desvio    # ~1 min  Apêndice C
python grafico4_matrizes.py            # ~2 min  Seção 5.2 e Tabela 5.3
python spsr_vs_blsa.py                 # ~1 min  Seções 5.3, 5.4 e 5.5
python spsr_vs_blsa.py --sinteticas    # ~1 min  Tabelas 5.4 e 5.6
```

Para os tempos com a mediana de cinco execuções, como na dissertação, acrescente `--repeticoes 5`. Leva cerca de cinco vezes mais.

No Windows, se os acentos aparecerem trocados, rode antes `$env:PYTHONIOENCODING="utf-8"` (PowerShell) ou `set PYTHONIOENCODING=utf-8` (Prompt de Comando).

## O que conferir

- **`caso_ribeiro.py`:** SPSR-Q e BLSA-Q dão a rota 1-2-3-8-12, TRNs 7/4/16/14 (total 41), 2 canais, 90 transceptores e "OK". O ILP de Ribeiro et al. reporta 84 transceptores. A diferença é explicada na Seção 5.1.
- **`capex_topologias.py`:**
  - redução média do pico de 27,9%;
  - acréscimo médio de CAPEX de 11,1%;
  - transceptores entre 84,3% e 94,5% do CAPEX;
  - CAPEX maior em 97 das 100 matrizes, igual em 3 e menor em 0.
  - Antes da tabela, o próprio script confere o CAPEX da Tabela 5.2 (US$ 4.847.456).
- **`capex_topologias.py --desvio`:** entre as topologias, a redução do pico é de 27,9% (desvio de 11,9) e o acréscimo de CAPEX é de 11,1% (desvio de 3,1), além das linhas da Tabela C.1.
- **`grafico4_matrizes.py`:** a última linha deve ser `Cenarios: 120 | divergencias grafico x equacao: 0 | SPSR != BLSA: 72`.
- **`spsr_vs_blsa.py`:**
  - TRN rede S/B: PAN EURO 100% = 228/256, EON 100% = 524/582, USANet 30% = 757/753;
  - pico do Japan 100% = 22/24.
- **`spsr_vs_blsa.py --sinteticas`:**
  - TRNs: sint-20 5% = 97/111, sint-50 2% = 160/190, sint-100 1% = 172/200;
  - pico: sint-20 100% = 154/128, sint-100 30% = 972/974.
- **Tempos:** compare a ordem de grandeza e a relação entre as heurísticas (a BLSA-Q é mais lenta), não os valores exatos.

## Outro endereço da API (opcional)

Por padrão, os scripts usam a API publicada. Para outro endereço, defina a variável `DESIGNQKD_API` antes de rodar:

```bash
export DESIGNQKD_API=http://127.0.0.1:8000        # Linux/macOS
$env:DESIGNQKD_API="http://127.0.0.1:8000"        # PowerShell
```

## Observações

- A API não armazena os pedidos recebidos. Os cenários são gerados localmente pelos scripts.
- Os arquivos de `resultados_esperados/` vêm de uma execução por heurística, sem `--repeticoes`. Por isso, os tempos ali diferem dos da dissertação, que usou a mediana de cinco execuções.
- Desde 02/12/2026, a SPSR-Q e a BLSA-Q usam a mesma regra de desempate entre caminhos de mesma distância (menos segmentos, depois a sequência de nós), descrita na Seção 3.4. Os números acima já correspondem a essa versão.

## Topologias

As 10 topologias de referência (Deutsche, Brasileira, Japão, EON, Finlândia, Pan European, NSFNet, USANet, Abilene e uma rede de seis nós) são cenários recorrentes na literatura de redes ópticas e não foram criadas neste trabalho. A Abilene, por exemplo, tem versão semelhante na SNDlib (Orlowski et al., 2010). O número de nós, os enlaces e as distâncias de cada uma estão no Apêndice A da dissertação.

## Licença

Os scripts estão sob a licença MIT (arquivo `LICENSE`). A licença cobre apenas o conteúdo deste repositório. A plataforma Design-QKD não faz parte dele.

## Como citar

Oliveira, J. L. *Design-QKD: Software para Planejamento e Análise de Redes QKD sobre Infraestrutura Óptica*. Dissertação (Mestrado em Ciência da Computação), Universidade Estadual de Feira de Santana, 2027.

DOI deste pacote (Zenodo, versão v1.0.0): [10.5281/zenodo.25567031](https://doi.org/10.5281/zenodo.25567031)
