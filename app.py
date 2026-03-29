import streamlit as st

from ui.styles import inject_styles
from ui.pages import home, single_analysis, comparison, methodology
from data.fetcher import fetch_stock, fetch_multiple
from analysis.fundamentals import FundamentalAnalyzer
from analysis.qualitative import QualitativeAnalyzer
from analysis.scoring import ScoringEngine
from data.schemas import StockAnalysis, ScoredStock
from utils.validators import validate_tickers
from utils.logger import setup_logging


def main():
    st.set_page_config(
        page_title="Analise Fundamentalista",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()
    setup_logging()

    # Sidebar
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 0.5rem 0;">
        <span style="font-size: 1.5rem; font-weight: 700;
                     background: linear-gradient(135deg, #4FC3F7, #81C784);
                     -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            StockAnalyzer
        </span>
    </div>
    """, unsafe_allow_html=True)

    page = st.sidebar.radio(
        "Navegacao",
        ["Inicio", "Analise Individual", "Comparativo", "Metodologia"],
        label_visibility="collapsed",
    )

    # Show analyzed tickers in sidebar
    if "scored_stocks" in st.session_state and st.session_state.scored_stocks:
        st.sidebar.markdown("---")
        st.sidebar.markdown("**Tickers analisados:**")
        for s in st.session_state.scored_stocks:
            st.sidebar.markdown(f"✅ {s.analysis.ticker} - {s.analysis.company_name}")

    # Process analysis trigger
    if st.session_state.get("trigger_analysis"):
        st.session_state["trigger_analysis"] = False
        raw_input = st.session_state.get("raw_ticker_input", "")
        tickers, errors = validate_tickers(raw_input)

        if errors:
            for e in errors:
                st.sidebar.warning(e)

        if tickers:
            scored_list = _run_analysis(tickers)
            st.session_state["scored_stocks"] = scored_list
            if len(scored_list) == 1:
                page = "Analise Individual"
            elif len(scored_list) > 1:
                page = "Comparativo"

    # Render pages
    if page == "Inicio":
        home.render()
    elif page == "Analise Individual":
        _page_single()
    elif page == "Comparativo":
        _page_comparison()
    elif page == "Metodologia":
        methodology.render()


def _run_analysis(tickers: list) -> list:
    """Run full analysis pipeline for a list of tickers."""
    scored_list = []
    engine = ScoringEngine()

    progress = st.progress(0, text="Iniciando analise...")
    total = len(tickers)

    for i, ticker in enumerate(tickers):
        progress.progress((i) / total, text=f"Analisando {ticker}...")

        raw = fetch_stock(ticker)
        if raw is None:
            st.warning(f"Nao foi possivel obter dados para '{ticker}'. Ticker ignorado.")
            continue

        fa = FundamentalAnalyzer(raw)
        val, prof, eff, debt, liq, growth, qual = fa.compute_all()

        qa = QualitativeAnalyzer(raw, qual, debt, prof, growth)
        qualitative = qa.analyze()

        analysis = StockAnalysis(
            ticker=ticker,
            company_name=raw.info.get("longName", ticker),
            sector=raw.info.get("sector", "N/A"),
            industry=raw.info.get("industry", "N/A"),
            currency=raw.info.get("currency", "USD"),
            market_cap=raw.info.get("marketCap"),
            valuation=val,
            profitability=prof,
            efficiency=eff,
            debt=debt,
            liquidity=liq,
            growth=growth,
            quality=qual,
            qualitative=qualitative,
            historical_revenue=fa.get_historical_revenue(),
            historical_net_income=fa.get_historical_net_income(),
            historical_margins=fa.get_historical_margins(),
            price_history=raw.history,
        )

        scored = engine.score(analysis)
        scored_list.append(scored)

    progress.progress(1.0, text="Analise completa!")
    return scored_list


def _page_single():
    """Single analysis page."""
    stocks = st.session_state.get("scored_stocks", [])
    if not stocks:
        st.info("Insira um ou mais tickers na pagina Inicio para comecar a analise.")
        return

    if len(stocks) == 1:
        single_analysis.render(stocks[0])
    else:
        selected = st.selectbox(
            "Selecione a empresa",
            [s.analysis.ticker for s in stocks],
            key="single_select",
        )
        for s in stocks:
            if s.analysis.ticker == selected:
                single_analysis.render(s)
                break


def _page_comparison():
    """Comparison page."""
    stocks = st.session_state.get("scored_stocks", [])
    if not stocks or len(stocks) < 2:
        st.info("Insira pelo menos 2 tickers na pagina Inicio para comparar.")
        return
    comparison.render(stocks)


if __name__ == "__main__":
    main()
