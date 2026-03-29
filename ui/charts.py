import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import List, Dict, Optional

from data.schemas import ScoredStock, StockAnalysis

# Color palette
COLORS = {
    "primary": "#4FC3F7",
    "secondary": "#81C784",
    "warning": "#FFB74D",
    "danger": "#E57373",
    "neutral": "#B0BEC5",
    "bg": "#0E1117",
    "card": "#1E1E2E",
    "text": "#FAFAFA",
}

PROFILE_COLORS = {
    "conservador": "#4FC3F7",
    "moderado": "#FFB74D",
    "agressivo": "#E57373",
}

CATEGORY_LABELS = {
    "valuation": "Valuation",
    "profitability": "Rentabilidade",
    "efficiency": "Eficiencia",
    "debt": "Endividamento",
    "liquidity": "Liquidez",
    "growth": "Crescimento",
    "quality": "Qualidade",
    "qualitative": "Qualitativa",
}

TICKER_COLORS = [
    "#4FC3F7", "#81C784", "#FFB74D", "#E57373", "#CE93D8",
    "#4DB6AC", "#FFD54F", "#F48FB1", "#90A4AE", "#AED581",
]


def _dark_layout(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=COLORS["text"])),
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["card"],
        font=dict(color=COLORS["text"], size=12),
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="#2D2D44", zerolinecolor="#2D2D44")
    fig.update_yaxes(gridcolor="#2D2D44", zerolinecolor="#2D2D44")
    return fig


def radar_chart(category_scores: Dict[str, float], ticker: str) -> go.Figure:
    """Radar chart for a single stock's category scores."""
    cats = list(CATEGORY_LABELS.keys())
    labels = [CATEGORY_LABELS[c] for c in cats]
    values = [category_scores.get(c, 50) for c in cats]
    values.append(values[0])  # close the polygon
    labels.append(labels[0])

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=labels,
        fill="toself",
        fillcolor=f"rgba(79, 195, 247, 0.2)",
        line=dict(color=COLORS["primary"], width=2),
        name=ticker,
    ))
    fig.update_layout(
        polar=dict(
            bgcolor=COLORS["card"],
            radialaxis=dict(
                visible=True, range=[0, 100],
                gridcolor="#2D2D44", linecolor="#2D2D44",
                tickfont=dict(size=10, color=COLORS["neutral"]),
            ),
            angularaxis=dict(
                gridcolor="#2D2D44", linecolor="#2D2D44",
                tickfont=dict(size=11, color=COLORS["text"]),
            ),
        ),
        paper_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"]),
        showlegend=False,
        margin=dict(l=60, r=60, t=30, b=30),
    )
    return fig


def multi_radar_chart(stocks: List[ScoredStock], profile: str) -> go.Figure:
    """Overlaid radar for multiple stocks."""
    cats = list(CATEGORY_LABELS.keys())
    labels = [CATEGORY_LABELS[c] for c in cats]
    labels_closed = labels + [labels[0]]

    fig = go.Figure()
    for i, s in enumerate(stocks):
        ps = _get_profile(s, profile)
        values = [ps.category_scores.get(c, 50) for c in cats]
        values.append(values[0])
        color = TICKER_COLORS[i % len(TICKER_COLORS)]
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=labels_closed,
            fill="toself",
            fillcolor=f"rgba({_hex_to_rgb(color)}, 0.1)",
            line=dict(color=color, width=2),
            name=s.analysis.ticker,
        ))

    fig.update_layout(
        polar=dict(
            bgcolor=COLORS["card"],
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="#2D2D44"),
            angularaxis=dict(gridcolor="#2D2D44", tickfont=dict(size=11, color=COLORS["text"])),
        ),
        paper_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"]),
        margin=dict(l=60, r=60, t=30, b=30),
    )
    return fig


def score_gauge(score: float, label: str) -> go.Figure:
    """Gauge chart for a score 0-100."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number=dict(suffix="", font=dict(size=36, color=COLORS["text"])),
        title=dict(text=label, font=dict(size=14, color=COLORS["neutral"])),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor=COLORS["neutral"]),
            bar=dict(color=COLORS["primary"], thickness=0.3),
            bgcolor=COLORS["card"],
            borderwidth=0,
            steps=[
                dict(range=[0, 30], color="#E5737330"),
                dict(range=[30, 50], color="#FFB74D30"),
                dict(range=[50, 70], color="#4FC3F730"),
                dict(range=[70, 85], color="#81C78430"),
                dict(range=[85, 100], color="#66BB6A30"),
            ],
        ),
    ))
    fig.update_layout(
        paper_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"]),
        height=200,
        margin=dict(l=20, r=20, t=40, b=10),
    )
    return fig


def heatmap_comparison(matrix: pd.DataFrame) -> go.Figure:
    """Heatmap: rows=metrics, columns=tickers."""
    # Normalize each row to 0-1 for color scale
    norm = matrix.copy()
    for idx in norm.index:
        row = norm.loc[idx]
        rmin, rmax = row.min(), row.max()
        if rmax != rmin:
            norm.loc[idx] = (row - rmin) / (rmax - rmin)
        else:
            norm.loc[idx] = 0.5

    # Format text annotations
    text = matrix.map(lambda v: f"{v:.2f}" if pd.notna(v) else "N/D")

    fig = go.Figure(go.Heatmap(
        z=norm.values,
        x=matrix.columns.tolist(),
        y=matrix.index.tolist(),
        text=text.values,
        texttemplate="%{text}",
        textfont=dict(size=11),
        colorscale=[
            [0, "#E57373"],
            [0.5, "#FFB74D"],
            [1, "#81C784"],
        ],
        showscale=False,
    ))
    return _dark_layout(fig, "Comparativo de Indicadores")


def historical_bars(series: Optional[pd.Series], title: str, color: str = None) -> go.Figure:
    """Bar chart for historical data (revenue, net income, etc)."""
    if series is None or series.empty:
        return _empty_chart("Dados historicos indisponiveis")

    color = color or COLORS["primary"]
    dates = [d.strftime("%Y") if hasattr(d, "strftime") else str(d) for d in series.index]

    fig = go.Figure(go.Bar(
        x=dates,
        y=series.values,
        marker_color=color,
        text=[f"{v/1e9:.1f}B" if abs(v) >= 1e9 else f"{v/1e6:.0f}M" for v in series.values],
        textposition="outside",
        textfont=dict(size=11, color=COLORS["text"]),
    ))
    return _dark_layout(fig, title)


def margin_trend_chart(margins_df: Optional[pd.DataFrame]) -> go.Figure:
    """Line chart for margin trends over time."""
    if margins_df is None or margins_df.empty:
        return _empty_chart("Dados de margens indisponiveis")

    fig = go.Figure()
    colors = [COLORS["primary"], COLORS["secondary"], COLORS["warning"]]
    dates = [d.strftime("%Y") if hasattr(d, "strftime") else str(d) for d in margins_df.index]

    for i, col in enumerate(margins_df.columns):
        fig.add_trace(go.Scatter(
            x=dates,
            y=margins_df[col].values * 100,
            mode="lines+markers",
            name=col,
            line=dict(color=colors[i % len(colors)], width=2),
            marker=dict(size=8),
        ))

    fig = _dark_layout(fig, "Evolucao das Margens (%)")
    fig.update_yaxes(ticksuffix="%")
    return fig


def side_by_side_bars(stocks: List[ScoredStock], profile: str) -> go.Figure:
    """Grouped bar chart comparing category scores."""
    cats = list(CATEGORY_LABELS.keys())
    labels = [CATEGORY_LABELS[c] for c in cats]

    fig = go.Figure()
    for i, s in enumerate(stocks):
        ps = _get_profile(s, profile)
        values = [ps.category_scores.get(c, 50) for c in cats]
        fig.add_trace(go.Bar(
            name=s.analysis.ticker,
            x=labels,
            y=values,
            marker_color=TICKER_COLORS[i % len(TICKER_COLORS)],
        ))

    fig.update_layout(barmode="group")
    return _dark_layout(fig, "Comparativo por Categoria")


def price_chart(history: Optional[pd.DataFrame], ticker: str) -> go.Figure:
    """Line chart for price history."""
    if history is None or history.empty:
        return _empty_chart("Historico de precos indisponivel")

    fig = go.Figure(go.Scatter(
        x=history.index,
        y=history["Close"],
        mode="lines",
        line=dict(color=COLORS["primary"], width=1.5),
        fill="tonexty",
        fillcolor="rgba(79, 195, 247, 0.1)",
    ))
    return _dark_layout(fig, f"Historico de Precos - {ticker}")


def _empty_chart(message: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(
        text=message, xref="paper", yref="paper",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=14, color=COLORS["neutral"]),
    )
    return _dark_layout(fig)


def _get_profile(s: ScoredStock, profile: str):
    if profile == "conservador":
        return s.conservative
    if profile == "agressivo":
        return s.aggressive
    return s.moderate


def _hex_to_rgb(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    return f"{int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}"
