from typing import Optional


def fmt_pct(value: Optional[float], decimals: int = 2) -> str:
    """Format as percentage pt-BR: 0.1523 -> '15,23%'"""
    if value is None:
        return "N/D"
    return f"{value * 100:,.{decimals}f}%".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_number(value: Optional[float], decimals: int = 2) -> str:
    """Format number pt-BR: 1234567.89 -> '1.234.567,89'"""
    if value is None:
        return "N/D"
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_currency(value: Optional[float], currency: str = "USD") -> str:
    """Format as currency."""
    if value is None:
        return "N/D"
    prefix = "R$ " if currency == "BRL" else "$ "
    return prefix + fmt_large_number(value)


def fmt_multiple(value: Optional[float], decimals: int = 1) -> str:
    """Format valuation multiple: 15.234 -> '15,2x'"""
    if value is None:
        return "N/D"
    return f"{value:,.{decimals}f}x".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_large_number(value: Optional[float]) -> str:
    """Abbreviate: 1_500_000_000 -> '1,5B'"""
    if value is None:
        return "N/D"
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if abs_val >= 1e12:
        return f"{sign}{abs_val / 1e12:,.1f}T".replace(".", ",")
    if abs_val >= 1e9:
        return f"{sign}{abs_val / 1e9:,.1f}B".replace(".", ",")
    if abs_val >= 1e6:
        return f"{sign}{abs_val / 1e6:,.1f}M".replace(".", ",")
    if abs_val >= 1e3:
        return f"{sign}{abs_val / 1e3:,.1f}K".replace(".", ",")
    return fmt_number(value, 0)


def fmt_score(value: Optional[float]) -> str:
    """Format score: 78.5 -> '78,5'"""
    if value is None:
        return "N/D"
    return f"{value:.1f}".replace(".", ",")


def score_color(score: float) -> str:
    """Return color hex based on score range."""
    if score >= 70:
        return "#81C784"
    if score >= 50:
        return "#4FC3F7"
    if score >= 30:
        return "#FFB74D"
    return "#E57373"


def grade_color(grade: str) -> str:
    """Return color hex based on grade."""
    if grade.startswith("A"):
        return "#81C784"
    if grade.startswith("B"):
        return "#4FC3F7"
    if grade.startswith("C"):
        return "#FFB74D"
    return "#E57373"
