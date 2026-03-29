import logging
from typing import Tuple, Optional

from config.settings import (
    SECTOR_RISK_MAP, SECTOR_BARRIER_MAP, SECTOR_REGULATORY_MAP,
    SECTOR_RATE_SENSITIVITY_MAP, SECTOR_GLOBAL_EXPOSURE_MAP,
)
from data.schemas import (
    RawStockData, QualitativeScores,
    QualityMetrics, DebtMetrics, ProfitabilityMetrics, GrowthMetrics,
)

logger = logging.getLogger(__name__)


class QualitativeAnalyzer:
    """Heuristic-based qualitative analysis using quantitative proxies."""

    def __init__(
        self,
        data: RawStockData,
        quality: Optional[QualityMetrics] = None,
        debt: Optional[DebtMetrics] = None,
        profitability: Optional[ProfitabilityMetrics] = None,
        growth: Optional[GrowthMetrics] = None,
    ):
        self._info = data.info
        self._sector = data.info.get("sector", "")
        self._quality = quality or QualityMetrics()
        self._debt = debt or DebtMetrics()
        self._prof = profitability or ProfitabilityMetrics()
        self._growth = growth or GrowthMetrics()

    def analyze(self) -> QualitativeScores:
        scores = QualitativeScores()
        results = {
            "governance": self._governance(),
            "competitive_advantage": self._competitive_advantage(),
            "barriers_to_entry": self._barriers_to_entry(),
            "regulatory_risk": self._regulatory_risk(),
            "currency_exposure": self._currency_exposure(),
            "interest_rate_sensitivity": self._interest_rate_sensitivity(),
            "sector_positioning": self._sector_positioning(),
            "revenue_concentration": self._revenue_concentration(),
            "business_sustainability": self._business_sustainability(),
        }

        scores.governance_proxy = results["governance"][0]
        scores.competitive_advantage = results["competitive_advantage"][0]
        scores.barriers_to_entry = results["barriers_to_entry"][0]
        scores.regulatory_risk = results["regulatory_risk"][0]
        scores.currency_exposure = results["currency_exposure"][0]
        scores.interest_rate_sensitivity = results["interest_rate_sensitivity"][0]
        scores.sector_positioning = results["sector_positioning"][0]
        scores.revenue_concentration = results["revenue_concentration"][0]
        scores.business_sustainability = results["business_sustainability"][0]
        scores.justifications = {k: v[1] for k, v in results.items()}

        return scores

    def _governance(self) -> Tuple[float, str]:
        score = 50.0
        reasons = []

        inst_pct = self._info.get("heldPercentInstitutions")
        if inst_pct is not None:
            if inst_pct > 0.7:
                score += 20
                reasons.append("Alta presenca institucional (>{:.0%})".format(inst_pct))
            elif inst_pct > 0.4:
                score += 10
                reasons.append("Presenca institucional moderada ({:.0%})".format(inst_pct))
            else:
                score -= 5
                reasons.append("Baixa presenca institucional ({:.0%})".format(inst_pct))

        div_yield = self._info.get("dividendYield")
        if div_yield and div_yield > 0:
            score += 10
            reasons.append("Paga dividendos regularmente")

        if self._quality.earnings_regularity is not None:
            if self._quality.earnings_regularity >= 1.0:
                score += 10
                reasons.append("Lucros positivos em todos os periodos")
            elif self._quality.earnings_regularity >= 0.75:
                score += 5

        return _clamp(score), "; ".join(reasons) if reasons else "Dados limitados para avaliacao de governanca"

    def _competitive_advantage(self) -> Tuple[float, str]:
        score = 50.0
        reasons = []

        gm = self._prof.gross_margin
        if gm is not None:
            if gm > 0.50:
                score += 20
                reasons.append("Margem bruta elevada ({:.1%}), indicando poder de precificacao".format(gm))
            elif gm > 0.35:
                score += 10
                reasons.append("Margem bruta solida ({:.1%})".format(gm))
            else:
                score -= 5

        roe = self._prof.roe
        d_e = self._debt.debt_to_equity
        if roe is not None and roe > 0.15:
            if d_e is not None and d_e < 100:
                score += 15
                reasons.append("ROE alto ({:.1%}) sem alavancagem excessiva".format(roe))
            else:
                score += 5
                reasons.append("ROE alto ({:.1%}), porem com alavancagem".format(roe))

        if self._quality.margin_stability is not None:
            if self._quality.margin_stability < 0.03:
                score += 10
                reasons.append("Margens muito estaveis ao longo do tempo")

        return _clamp(score), "; ".join(reasons) if reasons else "Dados insuficientes para avaliar vantagem competitiva"

    def _barriers_to_entry(self) -> Tuple[float, str]:
        base = SECTOR_BARRIER_MAP.get(self._sector, 50)
        score = float(base)
        reasons = [f"Setor {self._sector}: barreira base {base}/100"]

        gm = self._prof.gross_margin
        if gm is not None and gm > 0.50:
            score += 10
            reasons.append("Margem bruta alta sugere barreiras")

        mcap = self._info.get("marketCap")
        if mcap and mcap > 100e9:
            score += 10
            reasons.append("Grande escala (market cap > 100B)")
        elif mcap and mcap > 10e9:
            score += 5

        return _clamp(score), "; ".join(reasons)

    def _regulatory_risk(self) -> Tuple[float, str]:
        base = SECTOR_REGULATORY_MAP.get(self._sector, 50)
        score = 100 - float(base)  # Invert: high regulation = lower score (more risk)
        reasons = [f"Setor {self._sector}: risco regulatorio base {base}/100"]

        country = self._info.get("country", "")
        if country in ("Brazil", "China", "India", "Russia"):
            score -= 10
            reasons.append(f"Mercado emergente ({country}) aumenta risco regulatorio")

        return _clamp(score), "; ".join(reasons)

    def _currency_exposure(self) -> Tuple[float, str]:
        global_exp = SECTOR_GLOBAL_EXPOSURE_MAP.get(self._sector, 50)
        score = 100 - float(global_exp)  # Invert: high exposure = lower score
        reasons = []

        country = self._info.get("country", "")
        currency = self._info.get("currency", "")

        if country and country != "United States" and currency == "USD":
            score -= 10
            reasons.append("Opera fora dos EUA mas reporta em USD")
        elif country == "United States":
            score += 5
            reasons.append("Empresa americana com menor risco cambial domestico")

        reasons.insert(0, f"Setor {self._sector}: exposicao global {global_exp}/100")
        return _clamp(score), "; ".join(reasons)

    def _interest_rate_sensitivity(self) -> Tuple[float, str]:
        base_sensitivity = SECTOR_RATE_SENSITIVITY_MAP.get(self._sector, 50)
        score = 100 - float(base_sensitivity)
        reasons = [f"Setor {self._sector}: sensibilidade a juros {base_sensitivity}/100"]

        d_ebitda = self._debt.net_debt_ebitda
        if d_ebitda is not None:
            if d_ebitda > 3:
                score -= 15
                reasons.append("Alta alavancagem aumenta sensibilidade a juros")
            elif d_ebitda > 1.5:
                score -= 5
            elif d_ebitda < 0:
                score += 10
                reasons.append("Caixa liquido reduz sensibilidade a juros")

        return _clamp(score), "; ".join(reasons)

    def _sector_positioning(self) -> Tuple[float, str]:
        score = 50.0
        reasons = []

        rec = self._info.get("recommendationMean")
        if rec is not None:
            # 1 = strong buy, 5 = sell
            rec_score = max(0, (5 - rec) / 4 * 40)
            score += rec_score
            labels = {1: "Compra Forte", 2: "Compra", 3: "Neutro", 4: "Venda", 5: "Venda Forte"}
            nearest = min(labels.keys(), key=lambda x: abs(x - rec))
            reasons.append(f"Recomendacao de analistas: {labels[nearest]} ({rec:.1f})")

        rg = self._growth.revenue_growth_recent
        if rg is not None:
            if rg > 0.15:
                score += 15
                reasons.append("Crescimento de receita forte ({:.1%})".format(rg))
            elif rg > 0.05:
                score += 5
            elif rg < 0:
                score -= 10
                reasons.append("Receita em declinio ({:.1%})".format(rg))

        return _clamp(score), "; ".join(reasons) if reasons else "Dados limitados para posicionamento setorial"

    def _revenue_concentration(self) -> Tuple[float, str]:
        score = 50.0
        reasons = []

        mcap = self._info.get("marketCap")
        if mcap:
            if mcap > 100e9:
                score += 15
                reasons.append("Grande empresa tende a ser mais diversificada")
            elif mcap > 10e9:
                score += 5

        if self._quality.revenue_consistency is not None:
            if self._quality.revenue_consistency < 0.15:
                score += 15
                reasons.append("Receita muito estavel sugere diversificacao")
            elif self._quality.revenue_consistency < 0.30:
                score += 5

        n_analysts = self._info.get("numberOfAnalystOpinions")
        if n_analysts and n_analysts > 20:
            score += 10
            reasons.append(f"{n_analysts} analistas cobrindo a empresa")

        return _clamp(score), "; ".join(reasons) if reasons else "Dados insuficientes para avaliar concentracao de receita"

    def _business_sustainability(self) -> Tuple[float, str]:
        score = 50.0
        reasons = []

        if self._quality.fcf_consistency is not None and self._quality.fcf_consistency < 0.30:
            score += 10
            reasons.append("Fluxo de caixa consistente")

        rg = self._growth.revenue_cagr
        if rg is not None and rg > 0.05:
            score += 10
            reasons.append("Crescimento sustentado de receita")

        d_ebitda = self._debt.net_debt_ebitda
        if d_ebitda is not None and d_ebitda < 2:
            score += 10
            reasons.append("Endividamento controlado")

        er = self._quality.earnings_regularity
        if er is not None and er >= 0.75:
            score += 10
            reasons.append("Historico de lucros regulares")

        payout = self._info.get("payoutRatio")
        if payout is not None:
            if 0.1 < payout < 0.75:
                score += 5
                reasons.append("Payout ratio equilibrado ({:.0%})".format(payout))
            elif payout > 1:
                score -= 10
                reasons.append("Payout ratio acima de 100% e insustentavel")

        return _clamp(score), "; ".join(reasons) if reasons else "Dados insuficientes para avaliar sustentabilidade"


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))
