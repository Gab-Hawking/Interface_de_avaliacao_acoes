import streamlit as st

from data.schemas import ScoredStock
from ui.components import (
    score_card, metric_display, alerts_panel,
    strengths_weaknesses, company_header, section_header,
)
from ui.charts import radar_chart, score_gauge, historical_bars, margin_trend_chart, price_chart
from utils.formatters import fmt_pct, fmt_multiple, fmt_number


def render(scored: ScoredStock):
    """Full single-stock analysis dashboard."""
    a = scored.analysis

    # Company header
    company_header(a.ticker, a.company_name, a.sector, a.industry, a.currency, a.market_cap)

    # Score cards
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        score_card(scored.conservative, "Conservador", "#4FC3F7")
    with col2:
        score_card(scored.moderate, "Moderado", "#FFB74D")
    with col3:
        score_card(scored.aggressive, "Agressivo", "#E57373")

    # Radar chart
    st.markdown("---")
    profile = st.session_state.get("selected_profile", "moderado")
    ps = _get_profile(scored, profile)

    section_header("Visao Geral por Categoria")
    st.plotly_chart(radar_chart(ps.category_scores, a.ticker), use_container_width=True)

    # Justification
    st.info(ps.justification)

    # Alerts
    if ps.alerts:
        section_header("Alertas")
        alerts_panel(ps.alerts)

    # Strengths & Weaknesses
    section_header("Pontos Fortes e Fracos")
    strengths_weaknesses(ps.strengths, ps.weaknesses)

    # Detailed metrics tabs
    st.markdown("---")
    section_header("Indicadores Detalhados")

    tab_val, tab_rent, tab_efic, tab_div, tab_liq, tab_cresc, tab_qual, tab_quali = st.tabs([
        "Valuation", "Rentabilidade", "Eficiencia", "Endividamento",
        "Liquidez", "Crescimento", "Qualidade", "Qualitativa",
    ])

    with tab_val:
        c1, c2, c3 = st.columns(3)
        with c1:
            metric_display("P/L", fmt_multiple(a.valuation.pe_trailing))
            metric_display("PEG", fmt_multiple(a.valuation.peg_ratio))
        with c2:
            metric_display("P/VP", fmt_multiple(a.valuation.price_to_book))
            metric_display("EV/FCF", fmt_multiple(a.valuation.ev_fcf))
        with c3:
            metric_display("EV/EBITDA", fmt_multiple(a.valuation.ev_ebitda))

    with tab_rent:
        c1, c2, c3 = st.columns(3)
        with c1:
            metric_display("ROE", fmt_pct(a.profitability.roe))
            metric_display("ROA", fmt_pct(a.profitability.roa))
        with c2:
            metric_display("ROIC", fmt_pct(a.profitability.roic))
            metric_display("Margem Liquida", fmt_pct(a.profitability.net_margin))
        with c3:
            metric_display("Margem EBITDA", fmt_pct(a.profitability.ebitda_margin))
            metric_display("Margem Bruta", fmt_pct(a.profitability.gross_margin))

        if a.historical_margins is not None:
            st.plotly_chart(margin_trend_chart(a.historical_margins), use_container_width=True)

    with tab_efic:
        c1, c2 = st.columns(2)
        with c1:
            metric_display("Giro de Ativos", fmt_multiple(a.efficiency.asset_turnover))
        with c2:
            metric_display("Margem Operacional", fmt_pct(a.efficiency.operating_margin))

    with tab_div:
        c1, c2 = st.columns(2)
        with c1:
            metric_display("Div.Liq./EBITDA", fmt_multiple(a.debt.net_debt_ebitda))
            metric_display("D/E", fmt_number(a.debt.debt_to_equity))
        with c2:
            metric_display("Cobertura de Juros", fmt_multiple(a.debt.interest_coverage))
            metric_display("Alavancagem", fmt_multiple(a.debt.leverage_ratio))

    with tab_liq:
        c1, c2 = st.columns(2)
        with c1:
            metric_display("Liquidez Corrente", fmt_multiple(a.liquidity.current_ratio))
        with c2:
            metric_display("Liquidez Seca", fmt_multiple(a.liquidity.quick_ratio))

    with tab_cresc:
        c1, c2, c3 = st.columns(3)
        with c1:
            metric_display("CAGR Receita", fmt_pct(a.growth.revenue_cagr))
        with c2:
            metric_display("CAGR Lucro", fmt_pct(a.growth.profit_cagr))
        with c3:
            metric_display("Cresc. FCF", fmt_pct(a.growth.fcf_growth_yoy))

        if a.historical_revenue is not None:
            st.plotly_chart(
                historical_bars(a.historical_revenue, "Receita Historica", "#4FC3F7"),
                use_container_width=True,
            )
        if a.historical_net_income is not None:
            st.plotly_chart(
                historical_bars(a.historical_net_income, "Lucro Liquido Historico", "#81C784"),
                use_container_width=True,
            )

    with tab_qual:
        c1, c2 = st.columns(2)
        with c1:
            metric_display("Estabilidade de Margens",
                           fmt_pct(a.quality.margin_stability) if a.quality.margin_stability else "N/D",
                           "Desvio padrao das margens ao longo do tempo. Menor = mais estavel.")
            metric_display("Regularidade de Lucros",
                           fmt_pct(a.quality.earnings_regularity) if a.quality.earnings_regularity else "N/D",
                           "Percentual de anos com lucro positivo.")
        with c2:
            metric_display("Consistencia Receita",
                           fmt_number(a.quality.revenue_consistency) if a.quality.revenue_consistency else "N/D",
                           "Coeficiente de variacao da receita. Menor = mais consistente.")
            metric_display("Consistencia FCF",
                           fmt_number(a.quality.fcf_consistency) if a.quality.fcf_consistency else "N/D",
                           "Coeficiente de variacao do fluxo de caixa livre.")

    with tab_quali:
        q = a.qualitative
        items = [
            ("Governanca Corporativa", q.governance_proxy, "governance"),
            ("Vantagem Competitiva", q.competitive_advantage, "competitive_advantage"),
            ("Barreiras de Entrada", q.barriers_to_entry, "barriers_to_entry"),
            ("Risco Regulatorio", q.regulatory_risk, "regulatory_risk"),
            ("Exposicao Cambial", q.currency_exposure, "currency_exposure"),
            ("Sensibilidade a Juros", q.interest_rate_sensitivity, "interest_rate_sensitivity"),
            ("Posicionamento Setorial", q.sector_positioning, "sector_positioning"),
            ("Concentracao de Receita", q.revenue_concentration, "revenue_concentration"),
            ("Sustentabilidade do Negocio", q.business_sustainability, "business_sustainability"),
        ]
        for label, val, key in items:
            score_val = val if val is not None else 50
            color = "#81C784" if score_val >= 60 else "#FFB74D" if score_val >= 40 else "#E57373"
            justif = q.justifications.get(key, "Sem dados suficientes")
            with st.expander(f"{label}: **{score_val:.0f}/100**"):
                st.markdown(f"""
                <div style="margin-bottom: 0.5rem;">
                    <div style="background: #2D2D44; border-radius: 4px; height: 8px; width: 100%;">
                        <div style="background: {color}; border-radius: 4px; height: 8px;
                                    width: {score_val}%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"<span style='color: #B0BEC5;'>{justif}</span>", unsafe_allow_html=True)

    # Price chart
    st.markdown("---")
    section_header("Historico de Precos")
    st.plotly_chart(price_chart(a.price_history, a.ticker), use_container_width=True)


def _get_profile(scored: ScoredStock, profile: str):
    if profile == "conservador":
        return scored.conservative
    if profile == "agressivo":
        return scored.aggressive
    return scored.moderate
