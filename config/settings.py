# Cache TTLs (seconds)
CACHE_TTL_PRICES = 3600        # 1 hour for price data
CACHE_TTL_INFO = 43200         # 12 hours for .info data
CACHE_TTL_STATEMENTS = 86400   # 24 hours for financial statements

# Limits
MAX_TICKERS = 10
MIN_YEARS_FOR_CAGR = 2

# Alert thresholds
ALERT_THRESHOLDS = {
    "debt_to_ebitda_high": 4.0,
    "current_ratio_low": 1.0,
    "roe_negative": 0.0,
    "negative_fcf": 0.0,
    "negative_equity": 0.0,
    "margin_decline_pct": -0.10,
}

# Sector risk mapping (0 = low risk, 100 = high risk)
SECTOR_RISK_MAP = {
    "Technology": 40,
    "Communication Services": 45,
    "Consumer Cyclical": 55,
    "Consumer Defensive": 25,
    "Healthcare": 50,
    "Financial Services": 55,
    "Industrials": 45,
    "Energy": 60,
    "Utilities": 30,
    "Real Estate": 50,
    "Basic Materials": 55,
}

# Sector barrier-to-entry scores (higher = more barriers)
SECTOR_BARRIER_MAP = {
    "Technology": 35,
    "Communication Services": 50,
    "Consumer Cyclical": 30,
    "Consumer Defensive": 40,
    "Healthcare": 70,
    "Financial Services": 65,
    "Industrials": 55,
    "Energy": 75,
    "Utilities": 80,
    "Real Estate": 60,
    "Basic Materials": 65,
}

# Sector regulatory risk (higher = more regulated)
SECTOR_REGULATORY_MAP = {
    "Technology": 30,
    "Communication Services": 45,
    "Consumer Cyclical": 25,
    "Consumer Defensive": 35,
    "Healthcare": 75,
    "Financial Services": 80,
    "Industrials": 40,
    "Energy": 70,
    "Utilities": 85,
    "Real Estate": 50,
    "Basic Materials": 45,
}

# Sector interest rate sensitivity (higher = more sensitive)
SECTOR_RATE_SENSITIVITY_MAP = {
    "Technology": 30,
    "Communication Services": 35,
    "Consumer Cyclical": 45,
    "Consumer Defensive": 25,
    "Healthcare": 30,
    "Financial Services": 75,
    "Industrials": 40,
    "Energy": 35,
    "Utilities": 70,
    "Real Estate": 85,
    "Basic Materials": 40,
}

# Sector global exposure (higher = more global/currency exposed)
SECTOR_GLOBAL_EXPOSURE_MAP = {
    "Technology": 75,
    "Communication Services": 55,
    "Consumer Cyclical": 50,
    "Consumer Defensive": 60,
    "Healthcare": 65,
    "Financial Services": 45,
    "Industrials": 55,
    "Energy": 70,
    "Utilities": 15,
    "Real Estate": 15,
    "Basic Materials": 65,
}

# yfinance financial statement row label mapping
ROW_LABEL_MAP = {
    "total_revenue": ["Total Revenue", "Revenue", "Total Net Revenue", "Operating Revenue"],
    "net_income": ["Net Income", "Net Income Common Stockholders", "Net Income From Continuing Operations"],
    "ebitda": ["EBITDA", "Normalized EBITDA"],
    "operating_income": ["Operating Income", "Operating Revenue", "EBIT"],
    "interest_expense": ["Interest Expense", "Interest Expense Non Operating", "Net Interest Income"],
    "tax_provision": ["Tax Provision", "Income Tax Expense"],
    "pretax_income": ["Pretax Income", "Income Before Tax"],
    "gross_profit": ["Gross Profit"],
    "total_debt": ["Total Debt", "Long Term Debt And Capital Lease Obligation", "Total Long Term Debt"],
    "cash": ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments",
             "Cash Financial", "Cash Equivalents"],
    "total_assets": ["Total Assets"],
    "total_liabilities": ["Total Liabilities Net Minority Interest", "Total Liabilities"],
    "stockholders_equity": ["Stockholders Equity", "Total Equity Gross Minority Interest",
                            "Common Stock Equity"],
    "current_assets": ["Current Assets"],
    "current_liabilities": ["Current Liabilities"],
    "inventory": ["Inventory"],
    "free_cash_flow": ["Free Cash Flow"],
    "operating_cash_flow": ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"],
    "capital_expenditure": ["Capital Expenditure"],
}
