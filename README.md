# Design-QKD – pacote de reprodutibilidade

Scripts que reproduzem os resultados do Capítulo 5 da dissertação de mestrado **"Design-QKD: Software para Planejamento e Análise de Redes QKD sobre Infraestrutura Óptica"** (PGCC/UEFS, 2027), de Jaidan Lessa Oliveira. Ver o Apêndice B da dissertação.

Os scripts **não contêm o código da plataforma**. Cada um monta os cenários (topologia, demandas, parâmetros D e SKR, com sementes aleatórias fixas) e envia à API pública do Design-QKD o mesmo pedido que a interface web envia ao clicar em "Calcular". As rotas, os canais, os transceptores e os TRNs de cada enlace vêm da resposta da API. A partir dela, os scripts somam os totais, obtêm o pico de canais e calculam o CAPEX. O `grafico4_matrizes.py` também recalcula os TRNs, os canais e os transceptores pelas equações da dissertação e compara com os valores da API, e o `caso_ribeiro.py` compara a resposta com a solução do ILP de Ribeiro et al.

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
| `resultados_esperados/` | Saídas obtidas em 26/12/2026 com a API publicada |

## Requisitos

- Python 3.9 ou mais recente
- a biblioteca `requests` (instalada no passo 2, abaixo)
- acesso à internet, porque os cálculos são feitos pela API publicada

## Como rodar

**1. Obter os arquivos.** Com o Git:

```bash
git clone https://github.com/777-Conde/design-qkd-reprodutibilidade.git
cd design-qkd-reprodutibilidade
```

Sem o Git, use o botão **Code > Download ZIP** na página do repositório, extraia o arquivo e abra o terminal na pasta extraída.

**2. Criar um ambiente virtual e instalar a dependência.**

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux ou macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**3. Fazer o primeiro teste.**

```bash
cd scripts
python caso_ribeiro.py
```

Deve aparecer uma tabela que compara o Design-QKD com a solução ótima do ILP, com `OK` na linha "Situação".

**4. Rodar os demais.** Cada saída deve ser igual ao arquivo indicado de `resultados_esperados/`, com exceção dos tempos do `spsr_vs_blsa.py`.

### Essencial (cerca de 2 minutos)

Mostra que a plataforma coincide com o ILP de referência e reproduz o resultado principal da dissertação.

| Comando | Tempo | Reproduz | Resultado esperado |
|---|---|---|---|
| `python caso_ribeiro.py` | 10 s | Tabelas 5.1 e 5.2 | `caso_ribeiro.txt` |
| `python capex_topologias.py` | 1 min | Tabela 5.5 | `capex_topologias.txt` |

### Completo (mais 5 minutos)

Para conferir as demais tabelas.

| Comando | Tempo | Reproduz | Resultado esperado |
|---|---|---|---|
| `python capex_topologias.py --desvio` | 1 min | Apêndice C | `capex_topologias_desvio.txt` |
| `python grafico4_matrizes.py` | 2 min | Seção 5.2 e Tabela 5.3 | `grafico4_matrizes.txt` |
| `python spsr_vs_blsa.py` | 1 min | Seções 5.3, 5.4 e 5.5 | `spsr_vs_blsa_referencia.txt` |
| `python spsr_vs_blsa.py --sinteticas` | 1 min | Tabelas 5.4 e 5.6 | `spsr_vs_blsa_sinteticas.txt` |

### Opções

| Opção | Script | O que faz |
|---|---|---|
| `--detalhes` | `grafico4_matrizes.py` | Mostra os 120 cenários, um a um (`grafico4_matrizes_detalhes.txt`) |
| `--latex` | `capex_topologias.py` | Acrescenta as linhas da tabela em LaTeX |
| `--repeticoes 5` | `spsr_vs_blsa.py` | Mede o tempo pela mediana de cinco execuções, como na dissertação. Leva cerca de cinco vezes mais |

## O que conferir

Em todas as saídas, **S** é a SPSR-Q e **B** é a BLSA-Q. "S / B" mostra o valor de cada uma, não uma divisão.

- **`caso_ribeiro.py`:** rota 1-2-3-8-12, 41 TRNs, 2 canais e `OK` nas duas heurísticas. São 90 transceptores, contra 84 do ILP, diferença explicada na Seção 5.1.
- **`capex_topologias.py`:** redução média do pico de 27,9% e aumento médio do CAPEX de 11,1%. Antes da tabela, o script confere o CAPEX da Tabela 5.2 (US$ 4.847.456).
- **`capex_topologias.py --desvio`:** desvio entre as redes de 11,9 pontos percentuais na redução do pico e de 3,1 no aumento do CAPEX.
- **`grafico4_matrizes.py`:** 120 cenários, 28.986 rotas conferidas (canais, transceptores e TRNs), 0 divergências e 72 cenários com totais de TRNs diferentes entre S e B.
- **`spsr_vs_blsa.py`:** na USANet com 30% dos pares, a BLSA-Q usa menos TRNs (757 / 753). No Japão com 100%, ela aumenta o pico (22 / 24). São exemplos de que as tendências gerais têm exceções.
- **`spsr_vs_blsa.py --sinteticas`:** na rede de 100 nós com 30% dos pares, o pico é praticamente igual (972 / 974).
- **Tempos:** compare a ordem de grandeza, não os valores exatos. Em redes pequenas, a internet pesa mais que o cálculo.

**Como a média é calculada.** No `capex_topologias.py`, primeiro se tira a média das 10 matrizes de cada rede e, depois, a média simples das 10 redes, todas com o mesmo peso. Com `--desvio`, a segunda tabela calcula o percentual em cada matriz antes de tirar a média, e por isso os valores podem diferir um pouco.

## Se a API estiver fora do ar

Sem a API não é possível refazer os cálculos. Continuam disponíveis as saídas completas em `resultados_esperados/`, as topologias e o código que gera as demandas, o que permite comparar os mesmos cenários com outra implementação.

## Erros comuns

| Mensagem ou sintoma | O que fazer |
|---|---|
| `python` não é reconhecido, ou o Windows abre a loja | Instale o Python por https://www.python.org ou tente `py` no lugar de `python`. No Linux e no macOS, tente `python3` |
| `Activate.ps1` não pode ser carregado (execução de scripts desabilitada) | Pule a ativação e chame o Python do ambiente: na raiz, `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`; em `scripts`, `..\.venv\Scripts\python.exe caso_ribeiro.py` |
| `ModuleNotFoundError: No module named 'requests'` | A dependência não foi instalada nesse Python. Repita o passo 2 |
| `can't open file 'caso_ribeiro.py'` | O terminal não está na pasta `scripts`. Rode `cd scripts` |
| `Não foi possível conectar à API` | Verifique a internet e se a variável `DESIGNQKD_API` não ficou definida com outro endereço |
| `HTTPError` com código 5xx ou 429 | Falha ou limite temporário do servidor. Espere um minuto e rode de novo |
| Acentos trocados ao salvar a saída em arquivo no PowerShell | Antes, rode `$env:PYTHONIOENCODING="utf-8"` e `[Console]::OutputEncoding=[Text.Encoding]::UTF8` |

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
- A versão 1.1.0 mudou apenas a apresentação das saídas e este README. Os resultados numéricos são os mesmos da versão 1.0.0.

## Siglas e termos

| Termo | Significado |
|---|---|
| QKD | Distribuição quântica de chaves (*quantum key distribution*) |
| WDM | Multiplexação por divisão de comprimento de onda |
| TRN | Nó repetidor confiável (*trusted repeater node*), necessário quando o enlace passa da distância máxima |
| D | Distância máxima de um segmento QKD sem TRN, em km |
| SKR | Taxa de chave secreta de um canal (*secret key rate*), em kbps |
| K | Número de caminhos candidatos avaliados pela BLSA-Q |
| SPSR-Q | Heurística que usa sempre o caminho mais curto |
| BLSA-Q | Heurística que escolhe, entre os K caminhos mais curtos, o de menor carga |
| ILP | Programação linear inteira, usada como referência de solução ótima |
| CAPEX | Custo de implantação da rede, em dólares |
| Pico | Maior número de canais WDM em um único enlace |
| S/B | Valor da SPSR-Q / valor da BLSA-Q |

## Topologias

As 10 topologias de referência (Deutsche, Brasileira, Japão, EON, Finlândia, Pan European, NSFNet, USANet, Abilene e uma rede de seis nós) são cenários recorrentes na literatura de redes ópticas e não foram criadas neste trabalho. A Abilene, por exemplo, tem versão semelhante na SNDlib (Orlowski et al., 2010). O número de nós, os enlaces e as distâncias de cada uma estão no Apêndice A da dissertação.

Cada arquivo de `scripts/topologias/` tem duas seções:

```text
# NODES: 6
1 -231 -92        (nó, posição x, posição y)
...
# EDGES: 7
1 2 100           (nó, nó, distância em km)
...
```

As posições servem apenas para o desenho. O cálculo usa somente as distâncias dos enlaces.

## Licença

Os scripts estão sob a licença MIT (arquivo `LICENSE`). A licença cobre apenas o conteúdo deste repositório. A plataforma Design-QKD não faz parte dele.

## Como citar

Oliveira, J. L. *Design-QKD: Software para Planejamento e Análise de Redes QKD sobre Infraestrutura Óptica*. Dissertação (Mestrado em Ciência da Computação), Universidade Estadual de Feira de Santana, 2027.

DOI deste pacote no Zenodo, que leva sempre à versão mais recente: [10.5281/zenodo.25567030](https://doi.org/10.5281/zenodo.25567030)
