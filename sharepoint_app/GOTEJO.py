import streamlit as st
import pandas as pd
from datetime import datetime

# Inicializar dados na sessão
if "dados" not in st.session_state:
    st.session_state.dados = pd.DataFrame(columns=["ID", "Projeto", "Data", "Status", "Observação"])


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
        # garantir colunas existentes no DataFrame
        if "Horas" not in st.session_state.dados.columns:
            st.session_state.dados["Horas"] = 0.0
        if "Hora inicial" not in st.session_state.dados.columns:
            st.session_state.dados["Hora inicial"] = ""
        if "Hora final" not in st.session_state.dados.columns:
            st.session_state.dados["Hora final"] = ""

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
            columns=[
                "ID",
                "Projeto",
                "Data",
                "Status",
                "Observação",
                "Hora inicial",
                "Hora final",
                "Horas",
            ],
        )

        st.session_state.dados = pd.concat([st.session_state.dados, novo], ignore_index=True)
        st.success("Registrado!")


# Exibir dados
st.subheader("Dados Registrados")
st.dataframe(st.session_state.dados, use_container_width=True)

# Exportar para Excel
if not st.session_state.dados.empty:
    csv = st.session_state.dados.to_csv(index=False).encode("utf-8")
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
        st.session_state.dados.to_excel(writer, index=False, sheet_name='Registros')
    st.download_button(
        label="📥 Baixar Excel",
        data=output.getvalue(),
        file_name="projetos_irrigacao.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )