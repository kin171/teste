import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path

ARQUIVO = Path(__file__).with_name("registros.csv")
COLUNAS = ["ID", "Projeto", "Data", "Status", "Observação", "Hora inicial", "Hora final", "Horas"]


def arquivo_vazio():
    return not ARQUIVO.exists() or ARQUIVO.stat().st_size == 0


def carregar():
    if arquivo_vazio():
        return pd.DataFrame(columns=COLUNAS)
    # Observação como texto, para não transformar "001" em 1 nem "NA" em vazio
    return pd.read_csv(ARQUIVO, encoding="utf-8-sig", dtype={"Observação": str}, keep_default_na=False)


def salvar(registro):
    # acrescenta no fim do arquivo, sem reescrever os registros anteriores
    registro.to_csv(ARQUIVO, mode="a", header=arquivo_vazio(), index=False, encoding="utf-8-sig")


st.title("Registro de Projetos de Irrigação")

# Formulário de entrada
with st.form("registro"):
    col1, col2 = st.columns(2)

    with col1:
        projeto = st.selectbox("Projeto", [f"P{i}" for i in range(1, 23)])
        data = st.date_input("Data", datetime.now())
        hora_inicio = st.time_input("Hora inicial", datetime.now().time())
        hora_final = st.time_input("Hora final", datetime.now().time())

    with col2:
        status = st.selectbox("Status", ["Ativo", "Concluído", "Pausado", "Cancelado"])
        observacao = st.text_input("Observação")

    # cálculo de horas (dentro do form, para feedback imediato)
    if hora_final >= hora_inicio:
        delta = (datetime.combine(data, hora_final) - datetime.combine(data, hora_inicio))
    else:
        # se passar da meia-noite
        delta = (datetime.combine(data, hora_final) - datetime.combine(data, hora_inicio))
        delta = delta + pd.Timedelta(days=1)

    horas_decimais = delta.total_seconds() / 3600.0
    st.info(f"Tempo trabalhado: {horas_decimais:.2f} h")

    if st.form_submit_button("Registrar"):
        novo = pd.DataFrame(
            [[
                None,
                projeto,
                data,
                status,
                observacao,
                str(hora_inicio),
                str(hora_final),
                horas_decimais,
            ]],
            columns=COLUNAS,
        )

        try:
            salvar(novo)
            st.success("Registrado!")
        except OSError as erro:
            st.error(f"Não foi possível salvar. Se {ARQUIVO.name} estiver aberto no Excel, feche-o e tente de novo. ({erro})")


# Exibir dados
dados = carregar()
st.subheader("Dados Registrados")
st.dataframe(dados, use_container_width=True)

# Exportar para Excel
if not dados.empty:
    csv = dados.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Baixar CSV",
        data=csv,
        file_name="projetos_irrigacao.csv",
        mime="text/csv"
    )
    
    # Para Excel (xlsx) - via buffer
    # Streamlit não tem suporte nativo a xlsx, então usamos bytes
    from io import BytesIO
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        dados.to_excel(writer, index=False, sheet_name='Registros')
    st.download_button(
        label="📥 Baixar Excel",
        data=output.getvalue(),
        file_name="projetos_irrigacao.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )