from typing import List, Dict, Tuple
from dataclasses import asdict

import pandas as pd

from data.schemas import ScoredStock


class ComparisonEngine:
    """Multi-stock comparison and ranking."""

    def __init__(self, stocks: List[ScoredStock]):
        self._stocks = stocks

    def overall_ranking(self, profile: str = "moderado") -> List[Tuple[str, float, str]]:
        """Rank stocks by overall score. Returns [(ticker, score, grade), ...]."""
        results = []
        for s in self._stocks:
            ps = self._get_profile_score(s, profile)
            results.append((s.analysis.ticker, ps.score, ps.grade))
        return sorted(results, key=lambda x: x[1], reverse=True)

    def category_rankings(self, profile: str = "moderado") -> Dict[str, List[Tuple[str, float]]]:
        """Rank stocks within each category."""
        categories = ["valuation", "profitability", "efficiency", "debt",
                       "liquidity", "growth", "quality", "qualitative"]
        rankings = {}
        for cat in categories:
            cat_list = []
            for s in self._stocks:
                ps = self._get_profile_score(s, profile)
                cat_list.append((s.analysis.ticker, ps.category_scores.get(cat, 50)))
            rankings[cat] = sorted(cat_list, key=lambda x: x[1], reverse=True)
        return rankings

    def indicator_rankings(self) -> Dict[str, List[Tuple[str, float]]]:
        """Rank by individual indicators."""
        indicators = {
            "P/L": lambda s: s.analysis.valuation.pe_trailing,
            "P/VP": lambda s: s.analysis.valuation.price_to_book,
            "EV/EBITDA": lambda s: s.analysis.valuation.ev_ebitda,
            "ROE": lambda s: s.analysis.profitability.roe,
            "ROIC": lambda s: s.analysis.profitability.roic,
            "Margem Liquida": lambda s: s.analysis.profitability.net_margin,
            "Margem EBITDA": lambda s: s.analysis.profitability.ebitda_margin,
            "Div.Liq./EBITDA": lambda s: s.analysis.debt.net_debt_ebitda,
            "Liquidez Corrente": lambda s: s.analysis.liquidity.current_ratio,
            "CAGR Receita": lambda s: s.analysis.growth.revenue_cagr,
        }

        # Indicators where lower is better
        lower_better = {"P/L", "P/VP", "EV/EBITDA", "Div.Liq./EBITDA"}

        rankings = {}
        for name, getter in indicators.items():
            items = []
            for s in self._stocks:
                val = getter(s)
                if val is not None:
                    items.append((s.analysis.ticker, val))
            reverse = name not in lower_better
            rankings[name] = sorted(items, key=lambda x: x[1], reverse=reverse)

        return rankings

    def comparison_matrix(self) -> pd.DataFrame:
        """Build DataFrame: rows=metrics, columns=tickers. For heatmap."""
        metrics = {}
        for s in self._stocks:
            a = s.analysis
            metrics[a.ticker] = {
                "P/L": a.valuation.pe_trailing,
                "P/VP": a.valuation.price_to_book,
                "EV/EBITDA": a.valuation.ev_ebitda,
                "ROE": a.profitability.roe,
                "ROIC": a.profitability.roic,
                "ROA": a.profitability.roa,
                "Margem Liquida": a.profitability.net_margin,
                "Margem EBITDA": a.profitability.ebitda_margin,
                "Div.Liq./EBITDA": a.debt.net_debt_ebitda,
                "Cobertura Juros": a.debt.interest_coverage,
                "Liquidez Corrente": a.liquidity.current_ratio,
                "CAGR Receita": a.growth.revenue_cagr,
                "CAGR Lucro": a.growth.profit_cagr,
                "Giro de Ativos": a.efficiency.asset_turnover,
            }
        return pd.DataFrame(metrics)

    def _get_profile_score(self, s: ScoredStock, profile: str):
        if profile == "conservador":
            return s.conservative
        if profile == "agressivo":
            return s.aggressive
        return s.moderate
