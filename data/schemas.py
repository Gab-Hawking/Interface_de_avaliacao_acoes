from dataclasses import dataclass, field
from typing import Optional, List, Dict
import pandas as pd


@dataclass
class RawStockData:
    ticker: str
    info: Dict
    income_stmt: pd.DataFrame
    quarterly_income_stmt: pd.DataFrame
    balance_sheet: pd.DataFrame
    quarterly_balance_sheet: pd.DataFrame
    cashflow: pd.DataFrame
    quarterly_cashflow: pd.DataFrame
    history: pd.DataFrame
    fetch_timestamp: float = 0.0


@dataclass
class ValuationMetrics:
    pe_trailing: Optional[float] = None
    pe_forward: Optional[float] = None
    price_to_book: Optional[float] = None
    ev_ebitda: Optional[float] = None
    peg_ratio: Optional[float] = None
    ev_fcf: Optional[float] = None


@dataclass
class ProfitabilityMetrics:
    roe: Optional[float] = None
    roic: Optional[float] = None
    roa: Optional[float] = None
    net_margin: Optional[float] = None
    ebitda_margin: Optional[float] = None
    gross_margin: Optional[float] = None


@dataclass
class EfficiencyMetrics:
    asset_turnover: Optional[float] = None
    operating_margin: Optional[float] = None


@dataclass
class DebtMetrics:
    net_debt_ebitda: Optional[float] = None
    interest_coverage: Optional[float] = None
    debt_to_equity: Optional[float] = None
    leverage_ratio: Optional[float] = None


@dataclass
class LiquidityMetrics:
    current_ratio: Optional[float] = None
    quick_ratio: Optional[float] = None


@dataclass
class GrowthMetrics:
    revenue_cagr: Optional[float] = None
    profit_cagr: Optional[float] = None
    fcf_growth_yoy: Optional[float] = None
    revenue_growth_recent: Optional[float] = None


@dataclass
class QualityMetrics:
    margin_stability: Optional[float] = None
    earnings_regularity: Optional[float] = None
    revenue_consistency: Optional[float] = None
    fcf_consistency: Optional[float] = None


@dataclass
class QualitativeScores:
    governance_proxy: Optional[float] = None
    competitive_advantage: Optional[float] = None
    barriers_to_entry: Optional[float] = None
    regulatory_risk: Optional[float] = None
    currency_exposure: Optional[float] = None
    interest_rate_sensitivity: Optional[float] = None
    sector_positioning: Optional[float] = None
    revenue_concentration: Optional[float] = None
    business_sustainability: Optional[float] = None
    justifications: Dict[str, str] = field(default_factory=dict)


@dataclass
class StockAnalysis:
    ticker: str
    company_name: str
    sector: str
    industry: str
    currency: str
    market_cap: Optional[float] = None
    valuation: ValuationMetrics = field(default_factory=ValuationMetrics)
    profitability: ProfitabilityMetrics = field(default_factory=ProfitabilityMetrics)
    efficiency: EfficiencyMetrics = field(default_factory=EfficiencyMetrics)
    debt: DebtMetrics = field(default_factory=DebtMetrics)
    liquidity: LiquidityMetrics = field(default_factory=LiquidityMetrics)
    growth: GrowthMetrics = field(default_factory=GrowthMetrics)
    quality: QualityMetrics = field(default_factory=QualityMetrics)
    qualitative: QualitativeScores = field(default_factory=QualitativeScores)
    historical_revenue: Optional[pd.Series] = None
    historical_net_income: Optional[pd.Series] = None
    historical_margins: Optional[pd.DataFrame] = None
    price_history: Optional[pd.DataFrame] = None


@dataclass
class ProfileScore:
    score: float = 0.0
    grade: str = "N/A"
    justification: str = ""
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    alerts: List[str] = field(default_factory=list)
    category_scores: Dict[str, float] = field(default_factory=dict)


@dataclass
class ScoredStock:
    analysis: StockAnalysis = field(default_factory=lambda: StockAnalysis("", "", "", "", ""))
    conservative: ProfileScore = field(default_factory=ProfileScore)
    moderate: ProfileScore = field(default_factory=ProfileScore)
    aggressive: ProfileScore = field(default_factory=ProfileScore)
