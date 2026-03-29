import logging
import time
from typing import Optional, Dict

from data.schemas import RawStockData
from data.cache_manager import fetch_ticker_info, fetch_financial_statements, fetch_price_history

logger = logging.getLogger(__name__)


def fetch_stock(ticker: str) -> Optional[RawStockData]:
    """Fetch all data for a single ticker. Returns None if invalid."""
    logger.info(f"Fetching all data for {ticker}")

    info = fetch_ticker_info(ticker)
    if not info:
        logger.warning(f"No valid info for {ticker}")
        return None

    stmts = fetch_financial_statements(ticker)
    history = fetch_price_history(ticker)

    return RawStockData(
        ticker=ticker,
        info=info,
        income_stmt=stmts["income_stmt"],
        quarterly_income_stmt=stmts["quarterly_income_stmt"],
        balance_sheet=stmts["balance_sheet"],
        quarterly_balance_sheet=stmts["quarterly_balance_sheet"],
        cashflow=stmts["cashflow"],
        quarterly_cashflow=stmts["quarterly_cashflow"],
        history=history,
        fetch_timestamp=time.time(),
    )


def fetch_multiple(tickers: list[str]) -> Dict[str, Optional[RawStockData]]:
    """Fetch data for multiple tickers."""
    results = {}
    for ticker in tickers:
        results[ticker] = fetch_stock(ticker)
    return results
