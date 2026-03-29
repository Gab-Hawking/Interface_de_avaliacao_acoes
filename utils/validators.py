import re
from typing import List, Tuple

from config.settings import MAX_TICKERS


def validate_tickers(raw_input: str) -> Tuple[List[str], List[str]]:
    """Validate and sanitize ticker input. Returns (valid_tickers, errors)."""
    errors = []
    if not raw_input or not raw_input.strip():
        return [], ["Insira pelo menos um ticker."]

    parts = re.split(r'[,;\s]+', raw_input.strip())
    parts = [p for p in parts if p]

    if not parts:
        return [], ["Insira pelo menos um ticker."]

    seen = set()
    valid = []
    for raw in parts:
        ticker = sanitize_ticker(raw)
        if not ticker:
            errors.append(f"Ticker invalido: '{raw}'")
            continue
        if ticker in seen:
            continue
        seen.add(ticker)
        valid.append(ticker)

    if len(valid) > MAX_TICKERS:
        errors.append(f"Maximo de {MAX_TICKERS} tickers permitidos. Usando os primeiros {MAX_TICKERS}.")
        valid = valid[:MAX_TICKERS]

    return valid, errors


def sanitize_ticker(ticker: str) -> str:
    """Clean a single ticker string."""
    ticker = ticker.strip().upper()
    ticker = re.sub(r'[^A-Z0-9.\-]', '', ticker)
    if not ticker or len(ticker) > 15:
        return ""
    if not re.match(r'^[A-Z]', ticker):
        return ""
    return ticker
