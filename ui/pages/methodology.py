import streamlit as st

from ui.components import section_header


def render():
    """Methodology explanation page."""
    st.markdown("""
    <h2 style="color: #FAFAFA;">Metodologia de Analise</h2>
    <p style="color: #B0BEC5;">
        Entenda como calculamos os scores e classificacoes.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Scoring system
    section_header("Sistema de Pontuacao")
    st.markdown("""
    Cada empresa recebe uma nota de **0 a 100** para tres perfis de investidor:

    | Perfil | Foco Principal |
    |--------|---------------|
    | **Conservador** | Seguranca, baixa volatilidade, dividendos, baixo endividamento |
    | **Moderado** | Equilibrio entre crescimento e seguranca |
    | **Agressivo** | Alto crescimento, tolerancia a maior risco |

    A nota final e composta por **8 categorias**, cada uma com peso diferente conforme o perfil:
    """)

    st.markdown("""
    | Categoria | Conservador | Moderado | Agressivo |
    |-----------|:-----------:|:--------:|:---------:|
    | Valuation | 10% | 15% | 15% |
    | Rentabilidade | 15% | 15% | 10% |
    | Eficiencia | 5% | 10% | 10% |
    | Endividamento | **20%** | 15% | 5% |
    | Liquidez | **15%** | 10% | 5% |
    | Crescimento | 5% | 10% | **25%** |
    | Qualidade | **20%** | 15% | 15% |
    | Qualitativa | 10% | 10% | **15%** |
    """)

    # Grade scale
    section_header("Escala de Graus")
    st.markdown("""
    | Nota | Grau | Interpretacao |
    |------|------|--------------|
    | 90-100 | A+ | Excelente |
    | 80-89 | A | Muito Bom |
    | 70-79 | B+ | Bom |
    | 60-69 | B | Acima da Media |
    | 50-59 | C+ | Na Media |
    | 40-49 | C | Abaixo da Media |
    | 30-39 | D | Fraco |
    | 0-29 | E | Muito Fraco |
    """)

    # Metrics explained
    section_header("Indicadores Quantitativos")

    with st.expander("Valuation"):
        st.markdown("""
        - **P/L (Preco/Lucro)**: Preco da acao dividido pelo lucro por acao. Menor = mais barato.
        - **P/VP (Preco/Valor Patrimonial)**: Preco vs. valor contabil. Abaixo de 1 = desconto.
        - **EV/EBITDA**: Valor da empresa sobre geracao operacional de caixa. Referencia: 5-15x.
        - **PEG**: P/L ajustado pelo crescimento. Abaixo de 1 = possivel subvalorizacao.
        - **EV/FCF**: Valor da empresa sobre fluxo de caixa livre. Melhor que EV/EBITDA para empresas capital-intensivas.
        """)

    with st.expander("Rentabilidade"):
        st.markdown("""
        - **ROE**: Retorno sobre patrimonio. Acima de 15% e considerado bom.
        - **ROIC**: Retorno sobre capital investido. Mede eficiencia na alocacao de capital.
        - **ROA**: Retorno sobre ativos totais.
        - **Margem Liquida**: % da receita que vira lucro. Varia por setor.
        - **Margem EBITDA**: Proxy de geracao de caixa operacional.
        """)

    with st.expander("Endividamento"):
        st.markdown("""
        - **Divida Liquida/EBITDA**: Quantos anos de geracao de caixa para pagar a divida. Abaixo de 2x e saudavel.
        - **Cobertura de Juros**: Lucro operacional / despesas com juros. Acima de 3x e seguro.
        - **D/E (Divida/Patrimonio)**: Grau de alavancagem financeira.
        """)

    with st.expander("Crescimento"):
        st.markdown("""
        - **CAGR Receita**: Taxa composta de crescimento anual da receita (ultimos 3-4 anos).
        - **CAGR Lucro**: Mesmo calculo aplicado ao lucro liquido.
        - **Crescimento FCF**: Variacao ano a ano do fluxo de caixa livre.
        """)

    # Qualitative analysis
    section_header("Analise Qualitativa")
    st.markdown("""
    A analise qualitativa utiliza **proxies quantitativos** para estimar fatores que normalmente
    requerem analise humana. Os scores sao heuristicos e devem ser interpretados como indicativos:

    - **Governanca**: Presenca institucional, historico de dividendos, regularidade de lucros.
    - **Vantagem Competitiva**: Margens altas sustentadas, ROE elevado sem alavancagem excessiva.
    - **Barreiras de Entrada**: Mapeamento setorial + margem bruta + escala (market cap).
    - **Risco Regulatorio**: Classificacao por setor + pais de origem.
    - **Exposicao Cambial**: Exposicao global do setor + pais vs. moeda de reporte.
    - **Sensibilidade a Juros**: Setor + nivel de alavancagem.
    - **Posicionamento Setorial**: Recomendacoes de analistas + crescimento de receita.
    - **Concentracao de Receita**: Proxy por tamanho, estabilidade e cobertura de analistas.
    - **Sustentabilidade**: FCF consistente, crescimento, endividamento controlado.
    """)

    # Limitations
    section_header("Limitacoes")
    st.markdown("""
    - Os dados sao obtidos via Yahoo Finance e podem apresentar atrasos ou imprecisoes.
    - A analise qualitativa e baseada em heuristicas, nao em avaliacao direta da gestao.
    - O scoring nao substitui analise profissional de investimentos.
    - Resultados passados nao garantem desempenho futuro.
    - Alguns indicadores podem estar indisponiveis para determinadas empresas.

    **Este aplicativo e uma ferramenta de apoio a decisao, nao uma recomendacao de investimento.**
    """)
