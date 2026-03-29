import streamlit as st


def render():
    """Landing page with ticker input and profile selection."""
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0 1rem 0;">
        <h1 style="font-size: 2.5rem; font-weight: 700; margin: 0;
                   background: linear-gradient(135deg, #4FC3F7, #81C784);
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            Analise Fundamentalista de Acoes
        </h1>
        <p style="color: #B0BEC5; font-size: 1.1rem; margin-top: 0.5rem;">
            Avaliacao quantitativa e qualitativa profunda com classificacao por perfil de investidor
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    col1, col2 = st.columns([3, 1])

    with col1:
        ticker_input = st.text_input(
            "Insira os tickers (separados por virgula)",
            placeholder="Ex: AAPL, MSFT, GOOGL ou PETR4.SA, VALE3.SA",
            key="ticker_input",
            help="Use .SA para acoes brasileiras (ex: PETR4.SA). Maximo 10 tickers.",
        )

    with col2:
        profile = st.selectbox(
            "Perfil do Investidor",
            ["Conservador", "Moderado", "Agressivo"],
            index=1,
            key="profile_select",
        )

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        analyze = st.button("Analisar", type="primary", use_container_width=True)

    if analyze and ticker_input:
        st.session_state["raw_ticker_input"] = ticker_input
        st.session_state["selected_profile"] = profile.lower()
        st.session_state["trigger_analysis"] = True
        st.rerun()

    # Examples section
    st.markdown("---")
    st.markdown("""
    <div style="color: #B0BEC5; font-size: 0.9rem;">
        <strong>Exemplos:</strong><br>
        <code>AAPL, MSFT, GOOGL</code> - Acoes americanas<br>
        <code>PETR4.SA, VALE3.SA, ITUB4.SA</code> - Acoes brasileiras<br>
        <code>AAPL, PETR4.SA</code> - Comparacao entre mercados
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1E1E2E, #252540);
                    border-radius: 12px; padding: 1.2rem; border: 1px solid #2D2D44;
                    text-align: center; height: 180px;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">&#128200;</div>
            <div style="color: #4FC3F7; font-weight: 600; margin-bottom: 0.3rem;">
                Analise Profunda</div>
            <div style="color: #B0BEC5; font-size: 0.85rem;">
                25+ indicadores fundamentalistas com scoring inteligente</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1E1E2E, #252540);
                    border-radius: 12px; padding: 1.2rem; border: 1px solid #2D2D44;
                    text-align: center; height: 180px;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">&#9878;</div>
            <div style="color: #FFB74D; font-weight: 600; margin-bottom: 0.3rem;">
                Comparativo</div>
            <div style="color: #B0BEC5; font-size: 0.85rem;">
                Compare ate 10 empresas lado a lado com rankings detalhados</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1E1E2E, #252540);
                    border-radius: 12px; padding: 1.2rem; border: 1px solid #2D2D44;
                    text-align: center; height: 180px;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">&#127919;</div>
            <div style="color: #81C784; font-weight: 600; margin-bottom: 0.3rem;">
                Perfil de Risco</div>
            <div style="color: #B0BEC5; font-size: 0.85rem;">
                Classificacao automatica para investidores conservadores, moderados e agressivos</div>
        </div>
        """, unsafe_allow_html=True)
