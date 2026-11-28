import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Clima Recife | Dashboard",
    page_icon="🌦️",
    layout="wide"
)

BASE = Path(__file__).parent
BANCO = BASE / "dados" / "observatorio_climatico.duckdb"

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #eef2fa;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 1rem;
    max-width: 1600px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #142c50, #091c38);
}

section[data-testid="stSidebar"] * {
    color: white;
}

section[data-testid="stSidebar"] .stRadio label {
    color: white;
    font-weight: 600;
}

section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 10px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    padding: 9px;
    border-radius: 8px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #234c7e;
}

.topo {
    background: linear-gradient(110deg, #142c50, #1d3e6c);
    color: white;
    padding: 18px 22px;
    border-radius: 13px;
    margin-bottom: 13px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.topo h1 {
    color: white;
    font-size: 25px;
    margin: 0;
    font-weight: 800;
}

.topo p {
    color: #d6e4f7;
    margin: 3px 0 0 0;
    font-size: 13px;
}

.card {
    background: white;
    border: 1px solid #dce4f1;
    border-radius: 12px;
    padding: 16px;
    min-height: 105px;
    box-shadow: 0 3px 9px rgba(20,44,80,0.06);
}

.card-label {
    color: #334155;
    font-size: 12px;
    font-weight: 600;
}

.card-value {
    color: #142c50;
    font-size: 26px;
    font-weight: 800;
    margin-top: 9px;
}

.card-icon {
    font-size: 25px;
    float: left;
    margin-right: 12px;
}

.painel {
    background: white;
    border: 1px solid #dce4f1;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 3px 9px rgba(20,44,80,0.05);
    margin-bottom: 10px;
}

.painel-titulo {
    background: #142c50;
    color: white;
    padding: 10px 13px;
    font-size: 13px;
    font-weight: 700;
}

.painel-conteudo {
    padding: 12px;
}

.texto-pequeno {
    color: #64748b;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)

@st.cache_data
def carregar_dados():

    if not BANCO.exists():
        raise FileNotFoundError(
            f"Banco não encontrado: {BANCO}"
        )

    con = duckdb.connect(str(BANCO), read_only=True)

    try:
        df = con.execute("""
            SELECT
                data,
                temperatura_maxima,
                temperatura_minima,
                precipitacao
            FROM dados_climaticos
            ORDER BY data
        """).df()

    finally:
        con.close()

    df["data"] = pd.to_datetime(
        df["data"], errors="coerce"
    )

    colunas = [
        "temperatura_maxima",
        "temperatura_minima",
        "precipitacao"
    ]

    for coluna in colunas:
        df[coluna] = pd.to_numeric(
            df[coluna], errors="coerce"
        )

    return df.dropna(subset=["data"]).sort_values("data")

try:
    dados = carregar_dados()

except Exception as erro:
    st.error("Erro ao carregar os dados.")
    st.code(str(erro))
    st.stop()

if dados.empty:
    st.warning("Não existem registros no banco.")
    st.stop()

with st.sidebar:

    st.markdown(
        """
        <div style="text-align:center; padding:15px 0 25px 0;">
            <div style="font-size:55px;">🌦️</div>
            <h2 style="margin:0;">Clima Recife</h2>
            <p style="font-size:13px;">Dashboard</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    pagina = st.radio(
        "NAVEGAÇÃO",
        [
            "Visão Geral",
            "Análises",
            "Sobre"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### 📅 Período analisado")

    data_min = dados["data"].min().date()
    data_max = dados["data"].max().date()

    periodo = st.date_input(
        "Selecione o período",
        value=(data_min, data_max),
        min_value=data_min,
        max_value=data_max,
        format="DD/MM/YYYY"
    )

    st.divider()

    st.caption("Recife - Pernambuco")
    st.caption("Fonte: Open-Meteo")

if isinstance(periodo, (tuple, list)):

    if len(periodo) == 2:
        inicio, fim = periodo
    else:
        inicio = fim = periodo[0]

else:
    inicio = fim = periodo

df = dados[
    (dados["data"].dt.date >= inicio) &
    (dados["data"].dt.date <= fim)
].copy()

if df.empty:
    st.warning("Nenhum dado encontrado para o período.")
    st.stop()

precipitacao_total = df["precipitacao"].sum()
media_diaria = df["precipitacao"].mean()

dias_com_chuva = int(
    (df["precipitacao"] > 0).sum()
)

dias_sem_chuva = int(
    (df["precipitacao"] == 0).sum()
)

temperatura_media = (
    df["temperatura_maxima"].mean() +
    df["temperatura_minima"].mean()
) / 2

def mostrar_cabecalho():

    st.markdown(
        f"""
        <div class="topo">
            <div>
                <h1>📊 Dados Climáticos de Recife</h1>
                <p>Análises e indicadores do período</p>
            </div>
            <div style="font-size:13px; font-weight:600;">
                📅 {inicio.strftime('%d/%m/%Y')}
                – {fim.strftime('%d/%m/%Y')}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def cartao(icone, titulo, valor):

    st.markdown(
        f"""
        <div class="card">
            <div class="card-icon">{icone}</div>
            <div class="card-label">{titulo}</div>
            <div class="card-value">{valor}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

if pagina == "Visão Geral":

    mostrar_cabecalho()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        cartao(
            "🌧️",
            "Precipitação Acumulada",
            f"{precipitacao_total:.1f} mm"
        )

    with c2:
        cartao(
            "💧",
            "Média Diária de Chuva",
            f"{media_diaria:.2f} mm/dia"
        )

    with c3:
        cartao(
            "📅",
            "Dias com Chuva",
            f"{dias_com_chuva} de {len(df)}"
        )

    with c4:
        cartao(
            "🌡️",
            "Temp. Média",
            f"{temperatura_media:.1f} °C"
        )

    st.write("")

    esquerda, direita = st.columns(2)

    with esquerda:

        st.markdown(
            """
            <div class="painel">
                <div class="painel-titulo">
                    Precipitação Diária
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        fig_chuva = px.bar(
            df,
            x="data",
            y="precipitacao",
            labels={
                "data": "Data",
                "precipitacao": "Precipitação (mm)"
            }
        )

        fig_chuva.update_traces(
            marker_color="#1976df",
            hovertemplate=(
                "%{x|%d/%m/%Y}<br>"
                "%{y:.1f} mm<extra></extra>"
            )
        )

        fig_chuva.update_layout(
            height=290,
            margin=dict(l=10, r=10, t=10, b=10),
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis_title=None,
            yaxis_title="Precipitação (mm)",
            showlegend=False
        )

        st.plotly_chart(
            fig_chuva,
            use_container_width=True
        )

    with direita:

        st.markdown(
            """
            <div class="painel">
                <div class="painel-titulo">
                    Temperaturas Máximas e Mínimas
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        temperatura = df.melt(
            id_vars=["data"],
            value_vars=[
                "temperatura_maxima",
                "temperatura_minima"
            ],
            var_name="tipo",
            value_name="temperatura"
        )

        temperatura["tipo"] = temperatura["tipo"].replace({
            "temperatura_maxima": "Temperatura Máxima",
            "temperatura_minima": "Temperatura Mínima"
        })

        fig_temp = px.line(
            temperatura,
            x="data",
            y="temperatura",
            color="tipo",
            markers=True,
            color_discrete_map={
                "Temperatura Máxima": "#ef4444",
                "Temperatura Mínima": "#1976df"
            },
            labels={
                "data": "Data",
                "temperatura": "Temperatura (°C)",
                "tipo": ""
            }
        )

        fig_temp.update_layout(
            height=290,
            margin=dict(l=10, r=10, t=10, b=10),
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis_title=None,
            yaxis_title="Temperatura (°C)",
            legend=dict(
                orientation="h",
                y=1.12,
                x=0
            )
        )

        st.plotly_chart(
            fig_temp,
            use_container_width=True
        )

    st.write("")

    col_top, col_resumo, col_donut = st.columns(
        [1.15, 1, 1]
    )

    with col_top:

        st.markdown(
            """
            <div class="painel">
                <div class="painel-titulo">
                    Top 5 Dias com Mais Chuva
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        top5 = df.nlargest(
            5,
            "precipitacao"
        ).copy()

        top5 = top5.reset_index(drop=True)

        top5.insert(
            0,
            "#",
            range(1, len(top5) + 1)
        )

        top5["Data"] = top5["data"].dt.strftime(
            "%d/%m/%Y"
        )

        top5 = top5.rename(
            columns={
                "precipitacao": "Precipitação (mm)"
            }
        )

        st.dataframe(
            top5[["#", "Data", "Precipitação (mm)"]],
            use_container_width=True,
            hide_index=True,
            height=230
        )

    with col_resumo:

        with st.container(border=True):

            st.markdown(
                """
                <div class="painel-titulo">
                    Resumo do Período
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")

            linha1, valor1 = st.columns([1.5, 1])

            with linha1:
                st.write("🌧️ Total de Chuva")

            with valor1:
                st.markdown(
                    f"**{precipitacao_total:.1f} mm**"
                )

            st.divider()

            linha2, valor2 = st.columns([1.5, 1])

            with linha2:
                st.write("🌡️ Média de Temperatura")

            with valor2:
                st.markdown(
                    f"**{temperatura_media:.1f} °C**"
                )

            st.divider()

            linha3, valor3 = st.columns([1.5, 1])

            with linha3:
                st.write("☀️ Dias Sem Chuva")

            with valor3:
                st.markdown(
                    f"**{dias_sem_chuva} dias**"
                )

            st.divider()

            linha4, valor4 = st.columns([1.5, 1])

            with linha4:
                st.write("🌧️ Dias Com Chuva")

            with valor4:
                st.markdown(
                    f"**{dias_com_chuva} dias**"
                )
                
    with col_donut:

        st.markdown(
            """
            <div class="painel">
                <div class="painel-titulo">
                    Distribuição da Precipitação
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        fig_donut = go.Figure(
            data=[
                go.Pie(
                    labels=[
                        "Dias com Chuva",
                        "Dias sem Chuva"
                    ],
                    values=[
                        dias_com_chuva,
                        dias_sem_chuva
                    ],
                    hole=0.58,
                    marker=dict(
                        colors=[
                            "#1976df",
                            "#d9e1f0"
                        ]
                    ),
                    textinfo="percent",
                    textposition="inside"
                )
            ]
        )

        fig_donut.update_layout(
            height=240,
            margin=dict(l=5, r=5, t=5, b=5),
            showlegend=True,
            legend=dict(
                orientation="v",
                font=dict(size=10)
            ),
            paper_bgcolor="white"
        )

        st.plotly_chart(
            fig_donut,
            use_container_width=True
        )

    st.info(
        "Fonte: Open-Meteo Historical Weather API. "
        "Os dados são históricos e não representam uma previsão "
        "meteorológica nem comprovam a ocorrência de alagamentos."
    )

elif pagina == "Análises":

    mostrar_cabecalho()

    st.title("Análises Climáticas")

    st.write(
        "Consulte os arquivos e resultados produzidos "
        "durante o processamento dos dados."
    )

    arquivos = [
        "resumo_precipitacao.csv",
        "precipitacao_total.csv",
        "cinco_maiores_chuvas.csv",
        "classificacao_chuvas.csv",
        "sequencia_chuvosa.csv",
        "analise_temperaturas.csv",
        "recife_dados_tratados.csv"
    ]

    for nome in arquivos:

        caminho = BASE / "dados" / nome

        with st.expander(f"📄 {nome}"):

            if caminho.exists():

                try:
                    tabela = pd.read_csv(
                        caminho,
                        sep=None,
                        engine="python"
                    )

                    st.dataframe(
                        tabela,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.download_button(
                        "Baixar arquivo",
                        tabela.to_csv(index=False).encode("utf-8"),
                        file_name=nome,
                        mime="text/csv",
                        key=nome
                    )

                except Exception as erro:
                    st.error(str(erro))

            else:
                st.warning("Arquivo não encontrado.")

    st.subheader("Qualidade dos dados")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Registros",
        len(dados)
    )

    col2.metric(
        "Datas duplicadas",
        int(dados["data"].duplicated().sum())
    )

    col3.metric(
        "Valores ausentes",
        int(dados.isna().sum().sum())
    )

elif pagina == "Sobre":

    mostrar_cabecalho()

    st.title("Sobre o projeto")

    st.write("""
    O Observatório Climático Local tem como objetivo organizar,
    armazenar e analisar dados meteorológicos históricos da cidade
    do Recife, Pernambuco.

    A proposta é transformar registros de temperatura e
    precipitação em indicadores e visualizações que facilitem
    a compreensão do comportamento climático observado.
    """)

    st.subheader("Localização")

    st.write("Recife - Pernambuco")
    st.write("Latitude: -8.0476")
    st.write("Longitude: -34.8770")
    st.write("Fuso horário: America/Recife")

    st.subheader("Fonte dos dados")

    st.write("Open-Meteo Historical Weather API")

    st.markdown(
        "[Documentação oficial da Open-Meteo](https://open-meteo.com/)"
    )

    st.subheader("Variáveis")

    st.markdown("""
    | Variável | Unidade |
    |---|---|
    | Temperatura máxima | °C |
    | Temperatura mínima | °C |
    | Precipitação diária | mm |
    """)

    st.subheader("Limitações")

    st.info("""
    O estudo considera um recorte de 30 dias e um ponto geográfico.

    Os dados históricos da Open-Meteo podem ser derivados de modelos
    meteorológicos e reanálises, não devendo ser apresentados como
    medições diretas de uma estação local sem confirmação.

    A ocorrência de chuva não comprova, isoladamente, a ocorrência
    de enchentes ou alagamentos.

    Este painel não realiza previsão meteorológica nem emite alertas.
    """)

st.markdown("---")
st.markdown(
    """
    <div style="text-align:center;color:#64748b;font-size:12px;">
        CLIMA RECIFE • OBSERVATÓRIO CLIMÁTICO LOCAL<br>
        Python | Streamlit | DuckDB | Plotly
    </div>
    """,
    unsafe_allow_html=True
)
