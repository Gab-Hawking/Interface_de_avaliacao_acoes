import streamlit as st
from typing import Optional, List

from data.schemas import ProfileScore
from utils.formatters import fmt_pct, fmt_number, fmt_multiple, fmt_large_number, score_color, grade_color

# Metric tooltips (pt-BR explanations)
METRIC_TOOLTIPS = {
    "P/L": "Preco/Lucro: quantas vezes o lucro anual o mercado esta pagando pela acao. Menor = mais barato.",
    "P/VP": "Preco/Valor Patrimonial: relacao entre preco de mercado e valor contabil. Menor = mais barato.",
    "EV/EBITDA": "Valor da empresa / EBITDA: multiplo de geracao de caixa operacional. Menor = mais barato.",
    "PEG": "P/L dividido pelo crescimento de lucros. Abaixo de 1 indica que crescimento compensa o preco.",
    "EV/FCF": "Valor da empresa / Fluxo de Caixa Livre. Menor = mais barato.",
    "ROE": "Retorno sobre Patrimonio: quanto a empresa gera de lucro sobre o capital dos acionistas.",
    "ROIC": "Retorno sobre Capital Investido: eficiencia na alocacao de capital total.",
    "ROA": "Retorno sobre Ativos: quanto lucro e gerado por real de ativo.",
    "Margem Liquida": "Percentual da receita que sobra como lucro apos todos os custos.",
    "Margem EBITDA": "Percentual da receita como lucro operacional antes de juros, impostos e depreciacao.",
    "Giro de Ativos": "Receita gerada por real de ativo. Maior = mais eficiente.",
    "Margem Operacional": "Percentual da receita como lucro operacional.",
    "Div.Liq./EBITDA": "Divida liquida sobre geracao de caixa. Menor = menos endividado. Negativo = caixa liquido.",
    "Cobertura de Juros": "Quantas vezes o lucro operacional cobre as despesas com juros. Maior = mais seguro.",
    "D/E": "Divida/Patrimonio: grau de alavancagem financeira.",
    "Alavancagem": "Ativos totais / Patrimonio. Maior = mais alavancado.",
    "Liquidez Corrente": "Ativos circulantes / Passivos circulantes. Acima de 1 = pode cobrir obrigacoes de curto prazo.",
    "Liquidez Seca": "Similar a corrente, mas exclui estoques.",
    "CAGR Receita": "Taxa composta de crescimento anual da receita.",
    "CAGR Lucro": "Taxa composta de crescimento anual do lucro liquido.",
    "Cresc. FCF": "Crescimento do fluxo de caixa livre ano a ano.",
}


def score_card(profile_score: ProfileScore, profile_name: str, color: str):
    """Display a score card for one profile."""
    s = profile_score
    gc = grade_color(s.grade)

    st.markdown(f"""
    <div style="text-align: center; padding: 1rem;
                background: linear-gradient(135deg, #1E1E2E, #252540);
                border-radius: 12px; border: 1px solid #2D2D44;">
        <div style="color: #B0BEC5; font-size: 0.85rem; margin-bottom: 0.5rem;">
            {profile_name}
        </div>
        <div style="font-size: 2.8rem; font-weight: 800; color: {gc};
                    letter-spacing: 2px; line-height: 1;">
            {s.grade}
        </div>
        <div style="font-size: 1.5rem; font-weight: 600; color: {score_color(s.score)};
                    margin-top: 0.3rem;">
            {s.score:.1f}
        </div>
    </div>
    """, unsafe_allow_html=True)


def metric_display(label: str, value: str, tooltip: Optional[str] = None):
    """Display a single metric with optional tooltip."""
    tip = METRIC_TOOLTIPS.get(label, tooltip or "")
    st.metric(label=label, value=value, help=tip)


def alerts_panel(alerts: List[str]):
    """Display alert messages."""
    for alert in alerts:
        st.markdown(f"""
        <div style="background: rgba(229, 115, 115, 0.1);
                    border-left: 4px solid #E57373;
                    padding: 0.7rem 1rem;
                    border-radius: 0 8px 8px 0;
                    margin: 0.3rem 0;
                    color: #E57373; font-size: 0.9rem;">
            {alert}
        </div>
        """, unsafe_allow_html=True)


def strengths_weaknesses(strengths: List[str], weaknesses: List[str]):
    """Display strengths and weaknesses in two columns."""
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Pontos Fortes**")
        for s in strengths:
            st.markdown(f"""<div style="color: #81C784; padding: 0.3rem 0;">
                &#10003; {s}</div>""", unsafe_allow_html=True)
        if not strengths:
            st.markdown("<div style='color: #B0BEC5;'>Nenhum destaque positivo</div>",
                        unsafe_allow_html=True)
    with col2:
        st.markdown("**Pontos Fracos**")
        for w in weaknesses:
            st.markdown(f"""<div style="color: #E57373; padding: 0.3rem 0;">
                &#10007; {w}</div>""", unsafe_allow_html=True)
        if not weaknesses:
            st.markdown("<div style='color: #B0BEC5;'>Nenhum ponto fraco identificado</div>",
                        unsafe_allow_html=True)


def company_header(ticker: str, name: str, sector: str, industry: str,
                   currency: str, market_cap: Optional[float] = None):
    """Display company header with badges."""
    mcap_str = fmt_large_number(market_cap) if market_cap else "N/D"
    st.markdown(f"""
    <div style="padding: 1rem 0;">
        <h1 style="margin: 0; color: #FAFAFA; font-size: 2rem;">
            {ticker} <span style="color: #B0BEC5; font-weight: 400; font-size: 1.2rem;">
            {name}</span>
        </h1>
        <div style="margin-top: 0.5rem; display: flex; gap: 0.5rem; flex-wrap: wrap;">
            <span style="background: #252540; padding: 0.3rem 0.8rem; border-radius: 20px;
                         font-size: 0.8rem; color: #4FC3F7;">{sector}</span>
            <span style="background: #252540; padding: 0.3rem 0.8rem; border-radius: 20px;
                         font-size: 0.8rem; color: #B0BEC5;">{industry}</span>
            <span style="background: #252540; padding: 0.3rem 0.8rem; border-radius: 20px;
                         font-size: 0.8rem; color: #81C784;">Market Cap: {mcap_str}</span>
            <span style="background: #252540; padding: 0.3rem 0.8rem; border-radius: 20px;
                         font-size: 0.8rem; color: #FFB74D;">{currency}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def section_header(title: str):
    """Styled section header."""
    st.markdown(f"""
    <div style="font-size: 1.2rem; font-weight: 600; color: #B0BEC5;
                border-bottom: 2px solid #2D2D44; padding-bottom: 0.5rem;
                margin: 1.5rem 0 1rem 0;">
        {title}
    </div>
    """, unsafe_allow_html=True)
