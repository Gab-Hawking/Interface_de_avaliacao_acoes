from dataclasses import dataclass


@dataclass
class ProfileWeights:
    valuation: float
    profitability: float
    efficiency: float
    debt: float
    liquidity: float
    growth: float
    quality: float
    qualitative: float


CONSERVATIVE = ProfileWeights(
    valuation=0.10,
    profitability=0.15,
    efficiency=0.05,
    debt=0.20,
    liquidity=0.15,
    growth=0.05,
    quality=0.20,
    qualitative=0.10,
)

MODERATE = ProfileWeights(
    valuation=0.15,
    profitability=0.15,
    efficiency=0.10,
    debt=0.15,
    liquidity=0.10,
    growth=0.10,
    quality=0.15,
    qualitative=0.10,
)

AGGRESSIVE = ProfileWeights(
    valuation=0.15,
    profitability=0.10,
    efficiency=0.10,
    debt=0.05,
    liquidity=0.05,
    growth=0.25,
    quality=0.15,
    qualitative=0.15,
)

PROFILES = {
    "conservador": CONSERVATIVE,
    "moderado": MODERATE,
    "agressivo": AGGRESSIVE,
}

# Sub-weights within each category per profile
VALUATION_SUB = {
    "conservador": {"pe": 0.25, "pb": 0.25, "ev_ebitda": 0.25, "peg": 0.15, "ev_fcf": 0.10},
    "moderado":    {"pe": 0.20, "pb": 0.15, "ev_ebitda": 0.25, "peg": 0.20, "ev_fcf": 0.20},
    "agressivo":   {"pe": 0.15, "pb": 0.10, "ev_ebitda": 0.20, "peg": 0.30, "ev_fcf": 0.25},
}

PROFITABILITY_SUB = {
    "conservador": {"roe": 0.20, "roic": 0.15, "roa": 0.15, "net_margin": 0.25, "ebitda_margin": 0.25},
    "moderado":    {"roe": 0.25, "roic": 0.20, "roa": 0.10, "net_margin": 0.20, "ebitda_margin": 0.25},
    "agressivo":   {"roe": 0.30, "roic": 0.25, "roa": 0.10, "net_margin": 0.15, "ebitda_margin": 0.20},
}

EFFICIENCY_SUB = {
    "conservador": {"asset_turnover": 0.40, "operating_margin": 0.60},
    "moderado":    {"asset_turnover": 0.50, "operating_margin": 0.50},
    "agressivo":   {"asset_turnover": 0.50, "operating_margin": 0.50},
}

DEBT_SUB = {
    "conservador": {"net_debt_ebitda": 0.35, "interest_coverage": 0.30, "debt_to_equity": 0.20, "leverage": 0.15},
    "moderado":    {"net_debt_ebitda": 0.30, "interest_coverage": 0.25, "debt_to_equity": 0.25, "leverage": 0.20},
    "agressivo":   {"net_debt_ebitda": 0.25, "interest_coverage": 0.25, "debt_to_equity": 0.25, "leverage": 0.25},
}

LIQUIDITY_SUB = {
    "conservador": {"current_ratio": 0.55, "quick_ratio": 0.45},
    "moderado":    {"current_ratio": 0.55, "quick_ratio": 0.45},
    "agressivo":   {"current_ratio": 0.50, "quick_ratio": 0.50},
}

GROWTH_SUB = {
    "conservador": {"revenue_cagr": 0.40, "profit_cagr": 0.40, "fcf_growth": 0.20},
    "moderado":    {"revenue_cagr": 0.35, "profit_cagr": 0.35, "fcf_growth": 0.30},
    "agressivo":   {"revenue_cagr": 0.30, "profit_cagr": 0.30, "fcf_growth": 0.40},
}

QUALITY_SUB = {
    "conservador": {"margin_stability": 0.30, "earnings_regularity": 0.30, "revenue_consistency": 0.20, "fcf_consistency": 0.20},
    "moderado":    {"margin_stability": 0.25, "earnings_regularity": 0.25, "revenue_consistency": 0.25, "fcf_consistency": 0.25},
    "agressivo":   {"margin_stability": 0.20, "earnings_regularity": 0.25, "revenue_consistency": 0.25, "fcf_consistency": 0.30},
}

# Benchmark ranges for normalization: (worst_value, best_value)
BENCHMARKS = {
    "pe": (50, 8),
    "pb": (10, 0.5),
    "ev_ebitda": (30, 5),
    "peg": (3, 0.5),
    "ev_fcf": (40, 8),
    "roe": (0, 0.30),
    "roic": (0, 0.25),
    "roa": (0, 0.15),
    "net_margin": (0, 0.25),
    "ebitda_margin": (0, 0.40),
    "asset_turnover": (0, 2.0),
    "operating_margin": (0, 0.30),
    "net_debt_ebitda": (6, 0),
    "interest_coverage": (1, 15),
    "debt_to_equity": (300, 0),
    "leverage": (5, 1),
    "current_ratio": (0.5, 2.5),
    "quick_ratio": (0.3, 2.0),
    "revenue_cagr": (-0.05, 0.25),
    "profit_cagr": (-0.10, 0.30),
    "fcf_growth": (-0.20, 0.30),
    "margin_stability": (0.15, 0.01),
    "earnings_regularity": (0.5, 1.0),
    "revenue_consistency": (0.5, 0.05),
    "fcf_consistency": (0.5, 0.05),
}
