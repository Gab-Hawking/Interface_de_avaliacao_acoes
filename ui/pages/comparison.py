import streamlit as st
import pandas as pd

from typing import List
from data.schemas import ScoredStock
from analysis.comparison import ComparisonEngine
from ui.components import section_header
from ui.charts import (
    multi_radar_chart, heatmap_comparison, side_by_side_bars,
)
from utils.formatters import score_color, grade_color


def render(scored_stocks: List[ScoredStock]):
    """Multi-stock comparison page."""
    if len(scored_stocks) < 2:
        st.warning("Insira pelo menos 2 tickers para comparar.")
        return

    st.markdown("""
    <h2 style="color: #FAFAFA; margin-bottom: 0.5rem;">Comparativo de Empresas</h2>
    """, unsafe_allow_html=True)

    profile = st.session_state.get("selected_profile", "moderado")
    profile_label = {"conservador": "Conservador", "moderado": "Moderado", "agressivo": "Agressivo"}[profile]
    st.markdown(f"<span style='color: #B0BEC5;'>Perfil: <b>{profile_label}</b></span>",
                unsafe_allow_html=True)

    engine = ComparisonEngine(scored_stocks)

    # Overall ranking table
    section_header("Ranking Geral")
    ranking = engine.overall_ranking(profile)

    ranking_html = """<table style="width:100%; border-collapse: collapse;">
    <tr style="border-bottom: 2px solid #2D2D44;">
        <th style="text-align:left; padding:0.5rem; color:#B0BEC5;">#</th>
        <th style="text-align:left; padding:0.5rem; color:#B0BEC5;">Ticker</th>
        <th style="text-align:center; padding:0.5rem; color:#B0BEC5;">Score</th>
        <th style="text-align:center; padding:0.5rem; color:#B0BEC5;">Grau</th>
    </tr>"""

    for i, (ticker, score, grade) in enumerate(ranking, 1):
        sc = score_color(score)
        gc = grade_color(grade)
        bg = "#1E1E2E" if i % 2 == 0 else "transparent"
        medal = {1: "&#129351;", 2: "&#129352;", 3: "&#129353;"}.get(i, str(i))
        ranking_html += f"""
        <tr style="background: {bg}; border-bottom: 1px solid #2D2D44;">
            <td style="padding:0.5rem; font-size:1.1rem;">{medal}</td>
            <td style="padding:0.5rem; font-weight:600; color:#FAFAFA;">{ticker}</td>
            <td style="padding:0.5rem; text-align:center; color:{sc}; font-weight:700;
                       font-size:1.1rem;">{score:.1f}</td>
            <td style="padding:0.5rem; text-align:center; color:{gc}; font-weight:800;
                       font-size:1.2rem;">{grade}</td>
        </tr>"""

    ranking_html += "</table>"
    st.markdown(ranking_html, unsafe_allow_html=True)

    # Radar chart
    st.markdown("---")
    section_header("Radar Comparativo")
    st.plotly_chart(multi_radar_chart(scored_stocks, profile), use_container_width=True)

    # Heatmap
    st.markdown("---")
    section_header("Mapa de Calor - Indicadores")
    matrix = engine.comparison_matrix()
    if not matrix.empty:
        st.plotly_chart(heatmap_comparison(matrix), use_container_width=True)

    # Category bars
    st.markdown("---")
    section_header("Comparativo por Categoria")
    st.plotly_chart(side_by_side_bars(scored_stocks, profile), use_container_width=True)

    # Indicator rankings
    st.markdown("---")
    section_header("Rankings por Indicador")
    ind_rankings = engine.indicator_rankings()

    cols = st.columns(2)
    for i, (name, items) in enumerate(ind_rankings.items()):
        with cols[i % 2]:
            with st.expander(f"**{name}**", expanded=False):
                for rank, (ticker, val) in enumerate(items, 1):
                    color = "#81C784" if rank == 1 else "#FAFAFA" if rank <= 3 else "#B0BEC5"
                    st.markdown(
                        f"<span style='color:{color};'>{rank}. {ticker}: "
                        f"<b>{val:.2f}</b></span>",
                        unsafe_allow_html=True,
                    )
