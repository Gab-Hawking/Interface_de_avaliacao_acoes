import logging
import time

import pandas as pd
import streamlit as st
import yfinance as yf

from config.settings import CACHE_TTL_INFO, CACHE_TTL_STATEMENTS, CACHE_TTL_PRICES

logger = logging.getLogger(__name__)


@st.cache_data(ttl=CACHE_TTL_INFO, show_spinner=False)
def fetch_ticker_info(ticker: str) -> dict:
    """Fetch .info dict with caching."""
    logger.info(f"Cache MISS - fetching info for {ticker}")
    try:
        t = yf.Ticker(ticker)
        info = t.info
        if not info or info.get("regularMarketPrice") is None:
            logger.warning(f"Empty or invalid info for {ticker}")
            return {}
        return info
    except Exception as e:
        logger.error(f"Error fetching info for {ticker}: {e}")
        return {}


@st.cache_data(ttl=CACHE_TTL_STATEMENTS, show_spinner=False)
def fetch_financial_statements(ticker: str) -> dict:
    """Fetch all financial statements with caching."""
    logger.info(f"Cache MISS - fetching statements for {ticker}")
    try:
        t = yf.Ticker(ticker)
        return {
            "income_stmt": t.income_stmt,
            "quarterly_income_stmt": t.quarterly_income_stmt,
            "balance_sheet": t.balance_sheet,
            "quarterly_balance_sheet": t.quarterly_balance_sheet,
            "cashflow": t.cashflow,
            "quarterly_cashflow": t.quarterly_cashflow,
        }
    except Exception as e:
        logger.error(f"Error fetching statements for {ticker}: {e}")
        return {
            "income_stmt": pd.DataFrame(),
            "quarterly_income_stmt": pd.DataFrame(),
            "balance_sheet": pd.DataFrame(),
            "quarterly_balance_sheet": pd.DataFrame(),
            "cashflow": pd.DataFrame(),
            "quarterly_cashflow": pd.DataFrame(),
        }


@st.cache_data(ttl=CACHE_TTL_PRICES, show_spinner=False)
def fetch_price_history(ticker: str, period: str = "5y") -> pd.DataFrame:
    """Fetch price history with caching."""
    logger.info(f"Cache MISS - fetching price history for {ticker}")
    try:
        t = yf.Ticker(ticker)
        hist = t.history(period=period)
        return hist if hist is not None else pd.DataFrame()
    except Exception as e:
        logger.error(f"Error fetching history for {ticker}: {e}")
        return pd.DataFrame()
