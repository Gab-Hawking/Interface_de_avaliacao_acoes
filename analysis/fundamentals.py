import logging
from typing import Optional, Tuple

import numpy as np
import pandas as pd

from config.settings import ROW_LABEL_MAP
from data.schemas import (
    RawStockData, ValuationMetrics, ProfitabilityMetrics,
    EfficiencyMetrics, DebtMetrics, LiquidityMetrics,
    GrowthMetrics, QualityMetrics,
)

logger = logging.getLogger(__name__)


class FundamentalAnalyzer:
    """Computes all quantitative metrics from raw yfinance data."""

    def __init__(self, data: RawStockData):
        self._data = data
        self._info = data.info
        self._is = data.income_stmt
        self._bs = data.balance_sheet
        self._cf = data.cashflow

    def compute_all(self) -> Tuple[
        ValuationMetrics, ProfitabilityMetrics, EfficiencyMetrics,
        DebtMetrics, LiquidityMetrics, GrowthMetrics, QualityMetrics
    ]:
        return (
            self.valuation(),
            self.profitability(),
            self.efficiency(),
            self.debt(),
            self.liquidity(),
            self.growth(),
            self.quality(),
        )

    # --- Valuation ---
    def valuation(self) -> ValuationMetrics:
        ev = self._safe_info("enterpriseValue")
        fcf = self._latest_row(self._cf, "free_cash_flow")
        ebitda_val = self._latest_row(self._is, "ebitda")

        ev_fcf = None
        if ev and fcf and fcf > 0:
            ev_fcf = ev / fcf

        return ValuationMetrics(
            pe_trailing=self._safe_info("trailingPE"),
            pe_forward=self._safe_info("forwardPE"),
            price_to_book=self._safe_info("priceToBook"),
            ev_ebitda=self._safe_info("enterpriseToEbitda") or (ev / ebitda_val if ev and ebitda_val and ebitda_val > 0 else None),
            peg_ratio=self._safe_info("pegRatio"),
            ev_fcf=ev_fcf,
        )

    # --- Profitability ---
    def profitability(self) -> ProfitabilityMetrics:
        revenue = self._latest_row(self._is, "total_revenue")
        net_income = self._latest_row(self._is, "net_income")
        ebitda = self._latest_row(self._is, "ebitda")
        gross_profit = self._latest_row(self._is, "gross_profit")
        operating_income = self._latest_row(self._is, "operating_income")
        equity = self._latest_row(self._bs, "stockholders_equity")
        total_assets = self._latest_row(self._bs, "total_assets")
        total_debt = self._latest_row(self._bs, "total_debt")
        cash = self._latest_row(self._bs, "cash")
        tax_provision = self._latest_row(self._is, "tax_provision")
        pretax = self._latest_row(self._is, "pretax_income")

        # ROIC = NOPAT / Invested Capital
        roic = None
        if operating_income is not None and equity is not None:
            tax_rate = 0.25  # default
            if tax_provision is not None and pretax and pretax != 0:
                tax_rate = max(0, min(1, tax_provision / pretax))
            nopat = operating_income * (1 - tax_rate)
            invested = (equity or 0) + (total_debt or 0) - (cash or 0)
            if invested > 0:
                roic = nopat / invested

        return ProfitabilityMetrics(
            roe=self._safe_info("returnOnEquity") or (net_income / equity if net_income is not None and equity and equity != 0 else None),
            roic=roic,
            roa=self._safe_info("returnOnAssets") or (net_income / total_assets if net_income is not None and total_assets and total_assets != 0 else None),
            net_margin=self._safe_info("profitMargins") or (net_income / revenue if net_income is not None and revenue and revenue != 0 else None),
            ebitda_margin=self._safe_info("ebitdaMargins") or (ebitda / revenue if ebitda is not None and revenue and revenue != 0 else None),
            gross_margin=self._safe_info("grossMargins") or (gross_profit / revenue if gross_profit is not None and revenue and revenue != 0 else None),
        )

    # --- Efficiency ---
    def efficiency(self) -> EfficiencyMetrics:
        revenue = self._latest_row(self._is, "total_revenue")
        total_assets = self._latest_row(self._bs, "total_assets")

        return EfficiencyMetrics(
            asset_turnover=revenue / total_assets if revenue and total_assets and total_assets != 0 else None,
            operating_margin=self._safe_info("operatingMargins") or self._calc_operating_margin(),
        )

    def _calc_operating_margin(self) -> Optional[float]:
        op_income = self._latest_row(self._is, "operating_income")
        revenue = self._latest_row(self._is, "total_revenue")
        if op_income is not None and revenue and revenue != 0:
            return op_income / revenue
        return None

    # --- Debt ---
    def debt(self) -> DebtMetrics:
        total_debt = self._latest_row(self._bs, "total_debt")
        cash = self._latest_row(self._bs, "cash")
        ebitda = self._latest_row(self._is, "ebitda")
        op_income = self._latest_row(self._is, "operating_income")
        interest = self._latest_row(self._is, "interest_expense")
        total_assets = self._latest_row(self._bs, "total_assets")
        equity = self._latest_row(self._bs, "stockholders_equity")

        net_debt_ebitda = None
        if total_debt is not None and cash is not None and ebitda and ebitda != 0:
            net_debt_ebitda = (total_debt - cash) / ebitda

        interest_coverage = None
        if op_income is not None and interest is not None and interest != 0:
            interest_coverage = abs(op_income / interest)

        d_to_e = self._safe_info("debtToEquity")

        leverage = None
        if total_assets and equity and equity != 0:
            leverage = total_assets / equity

        return DebtMetrics(
            net_debt_ebitda=net_debt_ebitda,
            interest_coverage=interest_coverage,
            debt_to_equity=d_to_e,
            leverage_ratio=leverage,
        )

    # --- Liquidity ---
    def liquidity(self) -> LiquidityMetrics:
        current = self._safe_info("currentRatio")
        quick = self._safe_info("quickRatio")

        if quick is None:
            ca = self._latest_row(self._bs, "current_assets")
            inv = self._latest_row(self._bs, "inventory") or 0
            cl = self._latest_row(self._bs, "current_liabilities")
            if ca is not None and cl and cl != 0:
                quick = (ca - inv) / cl

        return LiquidityMetrics(current_ratio=current, quick_ratio=quick)

    # --- Growth ---
    def growth(self) -> GrowthMetrics:
        rev_series = self._get_row_series(self._is, "total_revenue")
        ni_series = self._get_row_series(self._is, "net_income")
        fcf_series = self._get_row_series(self._cf, "free_cash_flow")

        rev_cagr = self._calc_cagr(rev_series)
        profit_cagr = self._calc_cagr(ni_series)

        fcf_growth = None
        if fcf_series is not None and len(fcf_series) >= 2:
            latest = fcf_series.iloc[0]
            prev = fcf_series.iloc[1]
            if prev != 0:
                fcf_growth = (latest - prev) / abs(prev)

        return GrowthMetrics(
            revenue_cagr=rev_cagr,
            profit_cagr=profit_cagr,
            fcf_growth_yoy=fcf_growth,
            revenue_growth_recent=self._safe_info("revenueGrowth"),
        )

    # --- Quality ---
    def quality(self) -> QualityMetrics:
        margin_series = self._compute_margin_series()
        ni_series = self._get_row_series(self._is, "net_income")
        rev_series = self._get_row_series(self._is, "total_revenue")
        fcf_series = self._get_row_series(self._cf, "free_cash_flow")

        margin_stability = None
        if margin_series is not None and len(margin_series) >= 2:
            margin_stability = float(margin_series.std())

        earnings_reg = None
        if ni_series is not None and len(ni_series) >= 2:
            positive = (ni_series > 0).sum()
            earnings_reg = positive / len(ni_series)

        rev_consistency = self._coeff_variation(rev_series)
        fcf_consistency = self._coeff_variation(fcf_series)

        return QualityMetrics(
            margin_stability=margin_stability,
            earnings_regularity=earnings_reg,
            revenue_consistency=rev_consistency,
            fcf_consistency=fcf_consistency,
        )

    # --- Historical data for charts ---
    def get_historical_revenue(self) -> Optional[pd.Series]:
        return self._get_row_series(self._is, "total_revenue")

    def get_historical_net_income(self) -> Optional[pd.Series]:
        return self._get_row_series(self._is, "net_income")

    def get_historical_margins(self) -> Optional[pd.DataFrame]:
        rev = self._get_row_series(self._is, "total_revenue")
        ni = self._get_row_series(self._is, "net_income")
        ebitda = self._get_row_series(self._is, "ebitda")
        gross = self._get_row_series(self._is, "gross_profit")

        if rev is None or len(rev) == 0:
            return None

        data = {}
        if ni is not None:
            data["Margem Liquida"] = ni / rev
        if ebitda is not None:
            data["Margem EBITDA"] = ebitda / rev
        if gross is not None:
            data["Margem Bruta"] = gross / rev

        if not data:
            return None
        return pd.DataFrame(data, index=rev.index)

    # ---- Helpers ----
    def _safe_info(self, key: str) -> Optional[float]:
        val = self._info.get(key)
        if val is None:
            return None
        try:
            f = float(val)
            if np.isnan(f) or np.isinf(f):
                return None
            return f
        except (ValueError, TypeError):
            return None

    def _get_row(self, stmt: pd.DataFrame, label_key: str) -> Optional[pd.Series]:
        """Get a row from a financial statement using label mapping."""
        if stmt is None or stmt.empty:
            return None
        labels = ROW_LABEL_MAP.get(label_key, [])
        for label in labels:
            if label in stmt.index:
                row = stmt.loc[label]
                return row
        return None

    def _get_row_series(self, stmt: pd.DataFrame, label_key: str) -> Optional[pd.Series]:
        """Get row as a clean numeric series sorted by date."""
        row = self._get_row(stmt, label_key)
        if row is None:
            return None
        numeric = pd.to_numeric(row, errors="coerce").dropna()
        if numeric.empty:
            return None
        return numeric

    def _latest_row(self, stmt: pd.DataFrame, label_key: str) -> Optional[float]:
        """Get the most recent value for a row."""
        series = self._get_row_series(stmt, label_key)
        if series is None or len(series) == 0:
            return None
        val = float(series.iloc[0])
        if np.isnan(val) or np.isinf(val):
            return None
        return val

    def _calc_cagr(self, series: Optional[pd.Series]) -> Optional[float]:
        """Calculate CAGR from a time series."""
        if series is None or len(series) < 2:
            return None
        end_val = series.iloc[0]   # most recent
        start_val = series.iloc[-1]  # oldest
        n_years = len(series) - 1
        if start_val <= 0 or end_val <= 0:
            return None
        try:
            return (end_val / start_val) ** (1 / n_years) - 1
        except (ZeroDivisionError, ValueError):
            return None

    def _compute_margin_series(self) -> Optional[pd.Series]:
        """Compute net margin over time."""
        rev = self._get_row_series(self._is, "total_revenue")
        ni = self._get_row_series(self._is, "net_income")
        if rev is None or ni is None or len(rev) < 2:
            return None
        common_idx = rev.index.intersection(ni.index)
        if len(common_idx) < 2:
            return None
        return ni[common_idx] / rev[common_idx]

    def _coeff_variation(self, series: Optional[pd.Series]) -> Optional[float]:
        """Coefficient of variation = std / |mean|."""
        if series is None or len(series) < 2:
            return None
        mean = series.mean()
        if mean == 0:
            return None
        return float(series.std() / abs(mean))
