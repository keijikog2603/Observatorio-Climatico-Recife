# Observatório Climático Recife

## Sobre o projeto

O Observatório Climático Local é um projeto acadêmico que realiza a coleta, o tratamento, o armazenamento, a análise e a visualização de dados meteorológicos históricos do município do Recife, Pernambuco.

O objetivo é identificar características da precipitação e variações de temperatura, transformando dados meteorológicos em informações organizadas e acessíveis que contribuam para a compreensão dos períodos de chuvas intensas na região.

**Público-alvo:**
- Moradores do Recife, especialmente de regiões afetadas por chuvas intensas.
- Estudantes e pesquisadores.
- Pessoas interessadas em informações meteorológicas.

## Fonte dos dados

Os dados são obtidos por meio da API histórica Open-Meteo.

Fonte: https://open-meteo.com/

**Localidade:** Recife — Pernambuco, Brasil.

**Coordenadas:**
- Latitude: -8.0476
- Longitude: -34.8770

**Período analisado:** 25/05/2022 a 23/06/2022.

**Quantidade:** 30 dias consecutivos.

**Fuso horário:** America/Recife.

### Variáveis utilizadas

| Variável da API | Descrição | Unidade |
|---|---|---|
| temperature_2m_max | Temperatura máxima diária | °C |
| temperature_2m_min | Temperatura mínima diária | °C |
| precipitation_sum | Precipitação diária acumulada | mm |

## Tecnologias utilizadas

- **Python:** coleta e processamento dos dados.
- **Requests:** comunicação com a API Open-Meteo.
- **Pandas:** tratamento, organização e validação dos registros.
- **DuckDB:** armazenamento dos dados.
- **SQL:** consultas e análises.
- **Streamlit:** desenvolvimento do dashboard interativo.
- **Plotly:** criação de visualizações interativas.

## Preparação do ambiente

É necessário ter o Python instalado.

Entre na pasta dos scripts:

```cmd
cd "atividade do tempo(clima)"
```

Instale as dependências:

```cmd
py -m pip install -r requirements.txt
```

## Execução do projeto

### 1. Coleta dos dados

```cmd
py coleta.py
```

O programa acessa a API histórica Open-Meteo, coleta os dados meteorológicos e gera os arquivos JSON e CSV na pasta `dados/`.

### 2. Tratamento e armazenamento

```cmd
py banco.py
```

O programa realiza o tratamento e a validação dos dados e os armazena no banco DuckDB.

### 3. Execução das consultas SQL

```cmd
py -c "import duckdb; c=duckdb.connect('dados/observatorio_climatico.duckdb'); c.execute(open('consulta.sql', encoding='utf-8').read()); c.close(); print('Consultas executadas!')"
```

As consultas realizam as análises previstas e geram os resultados correspondentes.

### 4. Execução do dashboard

```cmd
py -m streamlit run app.py
```

O dashboard será aberto no navegador e apresentará os indicadores, gráficos e informações meteorológicas do período analisado.

## Banco de dados

O projeto utiliza o DuckDB para armazenar os registros meteorológicos.

A tabela principal é chamada `dados_climaticos` e possui os seguintes campos:

| Campo | Descrição |
|---|---|
| data | Data do registro |
| temperatura_maxima | Temperatura máxima diária |
| temperatura_minima | Temperatura mínima diária |
| precipitacao | Precipitação diária acumulada |

A data identifica o registro diário e é utilizada no controle de duplicidades.

## Dashboard

O dashboard interativo foi desenvolvido utilizando Streamlit e apresenta:

- Indicadores de precipitação e temperatura.
- Precipitação acumulada no período.
- Média diária de precipitação.
- Frequência de dias com chuva.
- Gráfico de precipitação diária.
- Gráfico de temperaturas máximas e mínimas.
- Ranking dos cinco dias com maior precipitação.
- Resumo e distribuição dos dados analisados.

## Resultados principais

Durante os 30 dias analisados, foram encontrados:

- **Precipitação total:** 521,5 mm.
- **Dias com chuva:** 28.
- **Dias sem chuva:** 2.
- **Média diária de precipitação:** 17,38 mm.
- **Maior precipitação diária:** 120,3 mm, em 28/05/2022.
- **Temperatura máxima média:** 26,64 °C.
- **Temperatura mínima média:** 22,35 °C.

## Qualidade e limitações dos dados

Foram realizadas verificações de qualidade, incluindo:
- Identificação de datas ausentes.
- Verificação de registros duplicados.
- Conferência da consistência entre temperaturas máximas e mínimas.
- Verificação de valores negativos de precipitação.
- Conferência da cobertura do período analisado.

A análise considera somente 30 dias consecutivos, uma localidade e três variáveis meteorológicas.

Os dados históricos da Open-Meteo podem ser provenientes de modelos meteorológicos e reanálises, não representando necessariamente medições diretas de uma estação meteorológica local.

Os resultados possuem finalidade histórica, informativa e educativa. Não constituem previsão meteorológica nem sistema de alerta de enchentes.

## Documentação

A pasta `escopo/` reúne os documentos acadêmicos relacionados ao planejamento e à documentação do projeto, incluindo o relatório final, o dicionário de dados e os materiais visuais da solução.

O relatório apresenta o processo de coleta, tratamento, armazenamento, análise e interpretação dos resultados.

## Reprodutibilidade

O projeto disponibiliza os scripts, as consultas SQL, as dependências e os arquivos de dados utilizados na análise.

Para reproduzir o processamento, instale as dependências e execute os programas na ordem indicada nesta documentação.
