# Projeto Final — Algoritmos e Estruturas de Dados

Soluções em Python para classificação eficiente de identificadores (Operação Sentinela) e planejamento de redes de custo mínimo (Operação Conecta Brasil).

## Pré-requisitos

Python 3, sem dependências externas. Os comandos abaixo utilizam `py` no Windows; em outros ambientes, utilize `python3`.

## Questão 1 — Operação Sentinela

### Solução

O Bloom Filter classifica identificadores usando um vetor de bits (`bytearray`) e hashes SHA-256 com prefixos distintos. Resultados negativos dispensam consultas ao banco; positivos são confirmados no SQLite. A leitura sequencial preserva os identificadores como texto e evita carregar todo o histórico na memória. O filtro é dimensionado pela capacidade e taxa desejada de falsos positivos, configuráveis pelo terminal.

```mermaid
flowchart TD
    A[Histórico de identificadores] --> B[Bloom Filter]
    A --> C[SQLite]
    D[Identificador consultado] --> E{Consulta ao filtro}
    B --> E
    E -->|Negativo| F[Definitivamente desconhecido]
    E -->|Positivo| G[Possivelmente conhecido]
    G --> H{Consulta ao SQLite}
    C --> H
    H -->|Existe| I[Encontrado]
    H -->|Não existe| J[Falso positivo]
    F --> K[Resultados e métricas]
    I --> K
    J --> K
```

### Organização do código

| Arquivo | Responsabilidade |
|---|---|
| main.py | Integração dos componentes e modos de execução. |
| bloom_filter.py | Dimensionamento, funções hash, inserção e consulta. |
| banco_dados.py | Leitura dos arquivos e operações no SQLite. |
| experimentos.py | Processamento, métricas e validação. |
| gerar_dados.py | Geração de dados reproduzíveis. |
| testes.py | Testes automatizados. |

### Complexidade

Para n registros, k hashes e m bits, a construção do filtro custa O(nk), a consulta O(k) no pior caso e o vetor ocupa O(m) bits, considerando identificadores de comprimento limitado. A confirmação indexada no SQLite acrescenta custo aproximadamente logarítmico.

### Resultados experimentais

2.000.000 de registros históricos e 500.000 consultas por cenário, com as mesmas entradas.

| Métrica | Cenário A | Cenário B | Cenário C |
|---|---:|---:|---:|
| Taxa desejada | 5% | 1% | 0,1% |
| Taxa observada | 4,974% | 0,984% | 0,094% |
| Consultas dispensadas | 427.732 | 445.691 | 449.697 |
| Verificações definitivas | 72.268 | 54.309 | 50.303 |
| Falsos positivos | 22.389 | 4.430 | 424 |
| Redução de acessos ao banco | 85,55% | 89,14% | 89,94% |
| Memória do vetor (MiB) | 1,49 | 2,29 | 3,43 |
| Tempo de construção do filtro | 15,53 s | 29,14 s | 35,60 s |
| Tempo das consultas | 8,68 s | 8,23 s | 7,73 s |
| Erros no resultado final | 0 | 0 | 0 |

As três configurações não apresentaram divergências finais. Taxas menores exigem mais memória, mas reduzem falsos positivos. A memória indicada é apenas a do vetor; não foi realizado um comparativo temporal com SQLite isolado.

### Como executar

A partir da raiz do projeto:

```powershell
cd primeira_questao
```

### Gerar os dados

```powershell
py gerar_dados.py --registros 2000000 --consultas 500000
```

### Consulta individual

```powershell
py main.py --modo individual --validar
```

Digite os identificadores desejados e pressione Ctrl+C
para encerrar e gerar o relatório.

### Consulta em lote

```powershell
py main.py --modo lote --taxa 0.01 --validar
```

### Executar os três cenários experimentais

```powershell
py main.py --modo experimentos --validar --pasta-saida resultados_finais
```

### Utilizar arquivos externos

```powershell
py main.py --historico outro_historico.txt --consultas outras_consultas.txt --modo lote --taxa 0.01 --validar
```

A quantidade de registros históricos é identificada
automaticamente quando a capacidade não é informada.

### Executar os testes automatizados

```powershell
py testes.py -v
```

### Consultar os parâmetros disponíveis

```powershell
py main.py --help
```

### Arquivos de saída

| Arquivo | Conteúdo |
|---|---|
| historico.sqlite | Repositório definitivo dos identificadores. |
| consultas_*.csv | Classificação das consultas em lote. |
| consultas_individuais.csv | Classificação das consultas individuais. |
| metricas.csv | Métricas dos experimentos ou consultas em lote. |
| metricas_individual.csv | Métricas das consultas individuais. |

Os resultados são gerados automaticamente e podem ser reproduzidos com os comandos acima.

Execuções realizadas no mesmo diretório podem sobrescrever
resultados anteriores.

---

## Questão 2 — Operação Conecta Brasil

### Solução

Os municípios e conexões formam um grafo não direcionado e ponderado. Kruskal seleciona as conexões em ordem crescente de custo, evitando ciclos com Union-Find próprio, otimizado por compressão de caminho e união por tamanho. Redes conexas produzem uma árvore geradora mínima; redes desconectadas produzem uma floresta geradora mínima e têm seus grupos identificados.

```mermaid
flowchart TD
    A[Leitura do arquivo de entrada] --> B[Inicialização do Union-Find]
    B --> C[Ordenação das conexões por custo]
    C --> J{Existem mais conexões?}
    D --> E{Municípios em grupos diferentes?}
    E -- Sim --> F[Selecionar conexão e unir grupos]
    E -- Não --> G[Descartar conexão]
    F --> H{Resta apenas um grupo?}
    H -- Sim --> I[Gerar resultados]
    H -- Não --> J{Existem mais conexões?}
    G --> J
    J -- Sim --> D
    J -- Não --> I
    I --> K[Gerar histórico e métricas]
```

### Organização do código

| Arquivo | Responsabilidade |
|---|---|
| union_find.py | Implementação da estrutura Union-Find. |
| kruskal.py | Seleção das conexões de menor custo. |
| arquivos.py | Leitura da rede e gravação das conexões e do histórico. |
| experimentos.py | Execução dos experimentos e medição de desempenho. |
| gerar_dados.py | Geração automática de redes conectadas e desconectadas. |
| testes.py | Testes automatizados. |
| main.py | Interface pelo terminal e controle da execução. |

### Complexidade

Para N municípios e M conexões, o tempo é O(N + M log M + M α(N)) e o espaço O(N + M). Em redes conexas, a ordenação domina assintoticamente. As operações Union-Find custam O(α(N)) amortizado. Uma rede com K componentes possui N − K conexões selecionadas.

### Resultados experimentais

| Métrica | Cenário A | Cenário B | Cenário C |
|---|---:|---:|---:|
| Municípios | 100 | 5.000 | 50.000 |
| Conexões disponíveis | 500 | 25.000 | 250.000 |
| Conexões selecionadas | 99 | 4.999 | 49.999 |
| Conexões descartadas | 401 | 20.001 | 200.001 |
| Custo original | 249.994 | 12.463.950 | 125.061.247 |
| Custo final | 12.218 | 582.884 | 5.916.589 |
| Economia percentual | 95,11% | 95,32% | 95,27% |
| Tempo total (s) | 0,005024 | 0,203550 | 1,908936 |
| Tempo do algoritmo (s) | 0,000232 | 0,015744 | 0,236257 |
| Pico de memória (MiB) | 0,260 | 4,437 | 45,233 |

Todas as redes experimentais ficaram conectadas. A economia superou 95% em relação à implantação de todas as conexões disponíveis. O pico de memória corresponde às alocações Python rastreadas pelo tracemalloc. No teste desconectado, foram identificados dois grupos, com seis conexões selecionadas e custo 1.465.

### Como executar

A partir da raiz do projeto:

```powershell
cd segunda_questao
```

### Gerar os dados

Para gerar uma rede pequena:

```powershell
py gerar_dados.py --municipios 7 --conexoes 11 --saida rede.txt
```

Para gerar os três cenários experimentais:

```powershell
py gerar_dados.py --municipios 100 --conexoes 500 --saida rede_A.txt

py gerar_dados.py --municipios 5000 --conexoes 25000 --saida rede_B.txt

py gerar_dados.py --municipios 50000 --conexoes 250000 --saida rede_C.txt
```

Para gerar uma rede desconectada:

```powershell
py gerar_dados.py --municipios 8 --conexoes 12 --saida rede_desconectada.txt --desconectada
```

### Executar uma rede individual

```powershell
py main.py --rede rede.txt
```

### Consultar a conectividade

```powershell
py main.py --rede rede.txt --consultar
```

Após o processamento, informe dois municípios
separados por espaço.

Exemplo:

```text
Municípios: 1 7
Municípios conectados.
```

Digite sair para encerrar as consultas.

### Executar os três cenários experimentais

```powershell
py main.py --modo experimentos --pasta-saida resultados
```

Os arquivos rede_A.txt, rede_B.txt e rede_C.txt
devem ser gerados antes dessa execução.

### Executar uma rede desconectada

```powershell
py main.py --rede rede_desconectada.txt --consultar
```

### Utilizar arquivos externos

O programa permite utilizar arquivos de entrada
diferentes dos exemplos gerados pelo projeto.

O formato esperado é:

```text
N M
A B C
A B C
...
```

Em que:

- N representa a quantidade de municípios.
- M representa a quantidade de conexões.
- A representa o município de origem.
- B representa o município de destino.
- C representa o custo da conexão.

Os municípios devem ser identificados por números
inteiros de 1 até N, e os custos devem ser inteiros
positivos.

Para executar um arquivo externo:

```powershell
py main.py --rede "caminho/do/arquivo.txt" --consultar
```

Não é necessário alterar o código-fonte.

### Executar os testes automatizados

```powershell
py testes.py -v
```

### Consultar os parâmetros disponíveis

```powershell
py main.py --help
```

```powershell
py gerar_dados.py --help
```

### Arquivos de saída

| Arquivo | Conteúdo |
|---|---|
| selecionadas.txt | Conexões selecionadas pelo algoritmo. |
| historico.txt | Histórico das conexões e evolução da conectividade. |
| metricas.csv | Métricas financeiras e de desempenho. |

Os resultados são organizados em subpastas
identificadas pelo nome da rede processada.

Exemplo:

```text
resultados/
├── rede_A/
│   ├── selecionadas.txt
│   └── historico.txt
├── rede_B/
│   ├── selecionadas.txt
│   └── historico.txt
├── rede_C/
│   ├── selecionadas.txt
│   └── historico.txt
└── metricas.csv
```

Os arquivos de saída são gerados automaticamente
durante a execução.

Execuções realizadas no mesmo diretório podem
sobrescrever resultados anteriores.

---

## Testes automatizados

Os quatro testes da primeira questão e os nove da segunda foram aprovados. Execute `py testes.py -v` dentro da pasta correspondente. Os testes abrangem classificação, métricas, integração, Union-Find, arquivos e casos de conectividade.

## Relatório técnico

O relatório técnico complementa este README com fundamentação, metodologia, resultados completos, discussão e limitações. Os arquivos de entrada podem ser gerados pelos scripts; os resultados não precisam estar previamente disponíveis.

## Referências

- [Enunciado do projeto](https://hackmd.io/@lgloria/SydJ1ZZymg)
- [Artigo original do Bloom Filter — Burton H. Bloom, 1970](https://doi.org/10.1145/362686.362692)
- [Documentação oficial do Python](https://docs.python.org/3/)
- [Documentação oficial do SQLite](https://www.sqlite.org/docs.html)
- [Artigo original de Kruskal (1956)](https://doi.org/10.1090/S0002-9939-1956-0078686-7)
