import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
import hashlib
from io import BytesIO

# Configuração da página
st.set_page_config(
    page_title="Auditor de Privacidade & LGPD",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Padrões Regex para detecção de Dados Pessoais e Sensíveis (LGPD)
PADROES_LGPD = {
    "CPF": {
        "regex": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
        "peso": 30,
        "categoria": "Dado Pessoal Identificador"
    },
    "E-mail": {
        "regex": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "peso": 15,
        "categoria": "Dado de Contato"
    },
    "Telefone": {
        "regex": r"\b(?:\+?55\s?)?(?:\(?\d{2}\)?\s?)?(?:9\d{4}|\d{4})-?\d{4}\b",
        "peso": 15,
        "categoria": "Dado de Contato"
    },
    "Cartão de Crédito": {
        "regex": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
        "peso": 35,
        "categoria": "Dado Financeiro Crítico"
    },
    "CEP": {
        "regex": r"\b\d{5}-?\d{3}\b",
        "peso": 10,
        "categoria": "Dado de Localização"
    }
}

# Palavras-chave nos nomes das colunas que indicam dados sensíveis (Art. 5º, II da LGPD)
COLUNAS_SENSIVEIS_KEYWORDS = [
    "saude", "saúde", "cid", "doenca", "doença", "diagnostico", "diagnóstico",
    "religiao", "religião", "etnia", "raca", "raça", "sindicato", "partido",
    "biometria", "salario", "salário", "renda", "nome", "cliente", "paciente"
]

@st.cache_data
def gerar_dados_exemplo() -> pd.DataFrame:
    """Gera um dataset fictício realista para demonstração instantânea."""
    dados = {
        "ID_Cliente": [101, 102, 103, 104, 105, 106],
        "Nome_Completo": [
            "Ana Paula Ferreira", "Carlos Eduardo Lima", "Mariana Souza",
            "Roberto Alves", "Fernanda Costa", "Lucas Mendes"
        ],
        "CPF": [
            "123.456.789-00", "987.654.321-11", "456.789.123-22",
            "321.654.987-33", "789.123.456-44", "654.321.987-55"
        ],
        "Email": [
            "ana.ferreira@email.com", "carlos.lima@empresa.com.br", "mari.souza@provedor.com",
            "roberto.alves@mail.com", "fernanda.costa@dominio.org", "lucas.mendes@site.com.br"
        ],
        "Telefone": [
            "(41) 99876-5432", "(11) 98765-4321", "(21) 97654-3210",
            "(41) 99123-4567", "(31) 98888-7777", "(51) 99999-1111"
        ],
        "Diagnostico_Saude": [
            "Hipertensão", "Nenhum", "Diabetes Tipo 2",
            "Asma", "Nenhum", "Alergia Severa"
        ],
        "Salario_Mensal": [4500.00, 7200.00, 3800.00, 9100.00, 5400.00, 6300.00],
        "Cidade": ["Curitiba", "São Paulo", "Rio de Janeiro", "Curitiba", "Belo Horizonte", "Porto Alegre"]
    }
    return pd.DataFrame(dados)

def auditar_dataframe(df: pd.DataFrame):
    """Analisa colunas e valores em busca de dados pessoais e sensíveis."""
    resultados = []
    score_total = 0

    for col in df.columns:
        amostra = df[col].dropna().astype(str).head(100)
        tipo_detectado = None
        categoria = "Dado Geral / Não Identificado"
        peso = 0
        ocorrencias = 0

        # 1. Verificação por Regex no conteúdo
        for tipo, info in PADROES_LGPD.items():
            matches = amostra.apply(lambda x: bool(re.search(info["regex"], x)))
            qtd = matches.sum()
            if qtd > 0 and (qtd / max(len(amostra), 1)) >= 0.3:
                tipo_detectado = tipo
                categoria = info["categoria"]
                peso = info["peso"]
                ocorrencias = int((df[col].dropna().astype(str).apply(lambda x: bool(re.search(info["regex"], x)))).sum())
                break

        # 2. Verificação semântica pelo nome da coluna caso o Regex não tenha pego
        if not tipo_detectado:
            col_lower = col.lower()
            if any(k in col_lower for k in ["saude", "saúde", "cid", "doenca", "diagnostico"]):
                tipo_detectado = "Dado Sensível (Saúde - Art. 5º II)"
                categoria = "Dado Pessoal Sensível"
                peso = 35
                ocorrencias = len(df[col].dropna())
            elif any(k in col_lower for k in ["nome", "cliente", "paciente", "funcionario"]):
                tipo_detectado = "Nome / Identificador Direto"
                categoria = "Dado Pessoal Identificador"
                peso = 20
                ocorrencias = len(df[col].dropna())
            elif any(k in col_lower for k in ["salario", "salário", "renda"]):
                tipo_detectado = "Dado Financeiro / Remuneração"
                categoria = "Dado Pessoal Restrito"
                peso = 20
                ocorrencias = len(df[col].dropna())

        if tipo_detectado:
            score_total += peso
            resultados.append({
                "Coluna": col,
                "Tipo Detectado": tipo_detectado,
                "Classificação LGPD": categoria,
                "Registros Expostos": ocorrencias,
                "Nível de Risco": "Alto" if peso >= 25 else "Médio"
            })

    score_final = min(score_total, 100)
    return pd.DataFrame(resultados), score_final

def mascarar_valor(valor, metodo: str) -> str:
    """Aplica mascaramento parcial ou hash SHA-256."""
    if pd.isna(valor):
        return valor
    texto = str(valor)
    if metodo == "Hash SHA-256 (Pseudonimização)":
        return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16] + "..."
    else:
        # Mascaramento visual preservando estrutura mínima
        if "@" in texto:
            partes = texto.split("@")
            return partes[0][:2] + "***@" + partes[1]
        elif len(texto) > 4:
            return texto[:3] + "*" * (len(texto) - 5) + texto[-2:]
        return "***"

# --- INTERFACE PRINCIPAL ---
st.title("🛡️ Auditor de Privacidade & LGPD em Tempo Real")
st.markdown(
    "Identifique automaticamente **Dados Pessoais e Sensíveis (Lei nº 13.709/2018)** em planilhas, "
    "avalie o risco de exposição e gere uma base anonimizada pronta para uso seguro."
)

# Sidebar: Fonte de Dados e Configurações
with st.sidebar:
    st.header("📂 1. Fonte de Dados")
    fonte = st.radio(
        "Escolha como carregar os dados:",
        ["Usar Dataset de Exemplo (Demo)", "Fazer Upload de CSV / Excel"]
    )

    df = None
    if fonte == "Fazer Upload de CSV / Excel":
        arquivo = st.file_uploader("Envie seu arquivo (.csv ou .xlsx)", type=["csv", "xlsx"])
        if arquivo is not None:
            try:
                if arquivo.name.endswith(".csv"):
                    df = pd.read_csv(arquivo, sep=None, engine="python")
                else:
                    df = pd.read_excel(arquivo)
            except Exception as e:
                st.error(f"Erro ao ler o arquivo: {e}")
    else:
        df = gerar_dados_exemplo()
        st.info("Base fictícia carregada automaticamente para demonstração.")

    st.divider()
    st.header("🔐 2. Técnica de Proteção")
    metodo_anonimizacao = st.selectbox(
        "Método de tratamento:",
        ["Mascaramento Parcial (Ex.: 123.***.***-00)", "Hash SHA-256 (Pseudonimização)"]
    )

if df is not None:
    df_auditoria, score_risco = auditar_dataframe(df)

    # KPIs principais
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de Registros", f"{len(df):,}")
    col2.metric("Colunas Analisadas", len(df.columns))
    col3.metric("Colunas com Dados LGPD", len(df_auditoria))
    
    status_risco = "Crítico" if score_risco >= 70 else ("Moderado" if score_risco >= 35 else "Baixo")
    col4.metric("Score de Risco LGPD", f"{score_risco}/100", delta=status_risco, delta_color="inverse")

    st.divider()

    # Abas organizadas
    tab1, tab2, tab3 = st.tabs([
        "📊 Diagnóstico & Gráficos",
        "🧹 Anonimização & Download",
        "📋 Prévia da Base Original"
    ])

    with tab1:
        if df_auditoria.empty:
            st.success("✅ Nenhum dado pessoal ou sensível crítico foi detectado automaticamente nesta base.")
        else:
            c_esq, c_dir = st.columns([1.2, 1])

            with c_esq:
                st.subheader("Mapeamento de Colunas Sensíveis")
                st.dataframe(df_auditoria, use_container_width=True, hide_index=True)

            with c_dir:
                st.subheader("Termômetro de Exposição LGPD")
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=score_risco,
                    domain={"x": [0, 1], "y": [0, 1]},
                    title={"text": "Índice de Risco (0 a 100)"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#D9381E" if score_risco >= 70 else "#F59E0B"},
                        "steps": [
                            {"range": [0, 35], "color": "#D1FAE5"},
                            {"range": [35, 70], "color": "#FEF3C7"},
                            {"range": [70, 100], "color": "#FEE2E2"}
                        ]
                    }
                ))
                fig_gauge.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
                st.plotly_chart(fig_gauge, use_container_width=True)

            # Gráfico de barras por classificação
            fig_bar = px.bar(
                df_auditoria,
                x="Coluna",
                y="Registros Expostos",
                color="Classificação LGPD",
                title="Volume de Registros Expostos por Coluna",
                text_auto=True
            )
            fig_bar.update_layout(height=350)
            st.plotly_chart(fig_bar, use_container_width=True)

    with tab2:
        st.subheader("Tratamento e Mitigação de Riscos")
        if df_auditoria.empty:
            st.info("Não há colunas marcadas para anonimização automática.")
        else:
            colunas_sugeridas = df_auditoria["Coluna"].tolist()
            colunas_selecionadas = st.multiselect(
                "Selecione as colunas que deseja proteger antes de exportar:",
                options=df.columns.tolist(),
                default=colunas_sugeridas
            )

            df_protegido = df.copy()
            for col in colunas_selecionadas:
                df_protegido[col] = df_protegido[col].apply(lambda x: mascarar_valor(x, metodo_anonimizacao))

            st.markdown("**Prévia dos Dados Tratados (Prontos para Compartilhamento ou BI):**")
            st.dataframe(df_protegido.head(10), use_container_width=True)

            # Botões de Download
            csv_buffer = df_protegido.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="⬇️ Baixar Planilha Anonimizada (.CSV)",
                data=csv_buffer,
                file_name="base_tratada_lgpd.csv",
                mime="text/csv",
                type="primary"
            )

    with tab3:
        st.subheader("Amostra dos Dados Brutos Carregados")
        st.dataframe(df.head(20), use_container_width=True)
