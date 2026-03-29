import logging
from typing import Dict, List, Optional

from config.scoring_weights import (
    PROFILES, BENCHMARKS,
    VALUATION_SUB, PROFITABILITY_SUB, EFFICIENCY_SUB,
    DEBT_SUB, LIQUIDITY_SUB, GROWTH_SUB, QUALITY_SUB,
    ProfileWeights,
)
from config.settings import ALERT_THRESHOLDS
from data.schemas import (
    StockAnalysis, ProfileScore, ScoredStock,
    ValuationMetrics, ProfitabilityMetrics, EfficiencyMetrics,
    DebtMetrics, LiquidityMetrics, GrowthMetrics, QualityMetrics,
    QualitativeScores,
)

logger = logging.getLogger(__name__)

# Category display names in pt-BR
CATEGORY_NAMES = {
    "valuation": "Valuation",
    "profitability": "Rentabilidade",
    "efficiency": "Eficiencia",
    "debt": "Endividamento",
    "liquidity": "Liquidez",
    "growth": "Crescimento",
    "quality": "Qualidade",
    "qualitative": "Qualitativa",
}

STRENGTH_MSGS = {
    "valuation": "Valuation atrativo com multiplos abaixo da media do mercado",
    "profitability": "Excelente rentabilidade, com ROE e margens acima da media",
    "efficiency": "Alta eficiencia operacional e bom giro de ativos",
    "debt": "Baixo endividamento e solida cobertura de juros",
    "liquidity": "Forte posicao de liquidez",
    "growth": "Crescimento robusto de receita e lucros",
    "quality": "Alta consistencia historica de resultados",
    "qualitative": "Bom posicionamento qualitativo (governanca, vantagem competitiva)",
}

WEAKNESS_MSGS = {
    "valuation": "Valuation esticado com multiplos acima da media",
    "profitability": "Rentabilidade abaixo do esperado",
    "efficiency": "Eficiencia operacional precisa melhorar",
    "debt": "Endividamento elevado pode representar risco",
    "liquidity": "Posicao de liquidez merece atencao",
    "growth": "Crescimento abaixo do esperado para o setor",
    "quality": "Historico de resultados inconsistente",
    "qualitative": "Fatores qualitativos apresentam riscos",
}


class ScoringEngine:
    """Converts raw metrics into 0-100 scores per investor profile."""

    def score(self, analysis: StockAnalysis) -> ScoredStock:
        return ScoredStock(
            analysis=analysis,
            conservative=self._score_profile(analysis, "conservador"),
            moderate=self._score_profile(analysis, "moderado"),
            aggressive=self._score_profile(analysis, "agressivo"),
        )

    def _score_profile(self, analysis: StockAnalysis, profile: str) -> ProfileScore:
        weights = PROFILES[profile]
        cat_scores = {
            "valuation": self._score_valuation(analysis.valuation, profile),
            "profitability": self._score_profitability(analysis.profitability, profile),
            "efficiency": self._score_efficiency(analysis.efficiency, profile),
            "debt": self._score_debt(analysis.debt, profile),
            "liquidity": self._score_liquidity(analysis.liquidity, profile),
            "growth": self._score_growth(analysis.growth, profile),
            "quality": self._score_quality(analysis.quality, profile),
            "qualitative": self._score_qualitative(analysis.qualitative),
        }

        final = sum(
            getattr(weights, cat) * s
            for cat, s in cat_scores.items()
        )

        grade = _score_to_grade(final)
        strengths = [STRENGTH_MSGS[c] for c, s in cat_scores.items() if s >= 70]
        weaknesses = [WEAKNESS_MSGS[c] for c, s in cat_scores.items() if s < 40]
        alerts = self._generate_alerts(analysis)
        justification = self._build_justification(final, grade, cat_scores, profile)

        return ProfileScore(
            score=round(final, 1),
            grade=grade,
            justification=justification,
            strengths=strengths,
            weaknesses=weaknesses,
            alerts=alerts,
            category_scores=cat_scores,
        )

    # --- Category scorers ---
    def _score_valuation(self, v: ValuationMetrics, profile: str) -> float:
        sub = VALUATION_SUB[profile]
        scores = {
            "pe": _normalize(v.pe_trailing, "pe"),
            "pb": _normalize(v.price_to_book, "pb"),
            "ev_ebitda": _normalize(v.ev_ebitda, "ev_ebitda"),
            "peg": _normalize(v.peg_ratio, "peg"),
            "ev_fcf": _normalize(v.ev_fcf, "ev_fcf"),
        }
        return _weighted_sum(scores, sub)

    def _score_profitability(self, p: ProfitabilityMetrics, profile: str) -> float:
        sub = PROFITABILITY_SUB[profile]
        scores = {
            "roe": _normalize(p.roe, "roe"),
            "roic": _normalize(p.roic, "roic"),
            "roa": _normalize(p.roa, "roa"),
            "net_margin": _normalize(p.net_margin, "net_margin"),
            "ebitda_margin": _normalize(p.ebitda_margin, "ebitda_margin"),
        }
        return _weighted_sum(scores, sub)

    def _score_efficiency(self, e: EfficiencyMetrics, profile: str) -> float:
        sub = EFFICIENCY_SUB[profile]
        scores = {
            "asset_turnover": _normalize(e.asset_turnover, "asset_turnover"),
            "operating_margin": _normalize(e.operating_margin, "operating_margin"),
        }
        return _weighted_sum(scores, sub)

    def _score_debt(self, d: DebtMetrics, profile: str) -> float:
        sub = DEBT_SUB[profile]
        scores = {
            "net_debt_ebitda": _normalize(d.net_debt_ebitda, "net_debt_ebitda"),
            "interest_coverage": _normalize(d.interest_coverage, "interest_coverage"),
            "debt_to_equity": _normalize(d.debt_to_equity, "debt_to_equity"),
            "leverage": _normalize(d.leverage_ratio, "leverage"),
        }
        return _weighted_sum(scores, sub)

    def _score_liquidity(self, l: LiquidityMetrics, profile: str) -> float:
        sub = LIQUIDITY_SUB[profile]
        scores = {
            "current_ratio": _normalize(l.current_ratio, "current_ratio"),
            "quick_ratio": _normalize(l.quick_ratio, "quick_ratio"),
        }
        return _weighted_sum(scores, sub)

    def _score_growth(self, g: GrowthMetrics, profile: str) -> float:
        sub = GROWTH_SUB[profile]
        scores = {
            "revenue_cagr": _normalize(g.revenue_cagr, "revenue_cagr"),
            "profit_cagr": _normalize(g.profit_cagr, "profit_cagr"),
            "fcf_growth": _normalize(g.fcf_growth_yoy, "fcf_growth"),
        }
        return _weighted_sum(scores, sub)

    def _score_quality(self, q: QualityMetrics, profile: str) -> float:
        sub = QUALITY_SUB[profile]
        scores = {
            "margin_stability": _normalize(q.margin_stability, "margin_stability"),
            "earnings_regularity": _normalize(q.earnings_regularity, "earnings_regularity"),
            "revenue_consistency": _normalize(q.revenue_consistency, "revenue_consistency"),
            "fcf_consistency": _normalize(q.fcf_consistency, "fcf_consistency"),
        }
        return _weighted_sum(scores, sub)

    def _score_qualitative(self, q: QualitativeScores) -> float:
        values = [
            q.governance_proxy, q.competitive_advantage, q.barriers_to_entry,
            q.regulatory_risk, q.currency_exposure, q.interest_rate_sensitivity,
            q.sector_positioning, q.revenue_concentration, q.business_sustainability,
        ]
        valid = [v for v in values if v is not None]
        if not valid:
            return 50.0
        return sum(valid) / len(valid)

    def _generate_alerts(self, a: StockAnalysis) -> List[str]:
        alerts = []
        d = a.debt
        if d.net_debt_ebitda is not None and d.net_debt_ebitda > ALERT_THRESHOLDS["debt_to_ebitda_high"]:
            alerts.append(f"ALERTA: Endividamento elevado (Div. Liq./EBITDA = {d.net_debt_ebitda:.1f}x)")
        if d.interest_coverage is not None and d.interest_coverage < 1.5:
            alerts.append(f"ALERTA: Cobertura de juros baixa ({d.interest_coverage:.1f}x)")

        l = a.liquidity
        if l.current_ratio is not None and l.current_ratio < ALERT_THRESHOLDS["current_ratio_low"]:
            alerts.append(f"ALERTA: Liquidez corrente abaixo de 1 ({l.current_ratio:.2f})")

        g = a.growth
        if g.fcf_growth_yoy is not None and g.fcf_growth_yoy < -0.50:
            alerts.append("ALERTA: Queda acentuada no fluxo de caixa livre")

        p = a.profitability
        if p.roe is not None and p.roe < 0:
            alerts.append("ALERTA: ROE negativo indica prejuizo sobre patrimonio")
        if p.net_margin is not None and p.net_margin < 0:
            alerts.append("ALERTA: Margem liquida negativa")

        return alerts

    def _build_justification(self, score: float, grade: str, cat_scores: Dict, profile: str) -> str:
        profile_label = {"conservador": "Conservador", "moderado": "Moderado", "agressivo": "Agressivo"}[profile]
        best = max(cat_scores, key=cat_scores.get)
        worst = min(cat_scores, key=cat_scores.get)

        text = f"Para o perfil {profile_label}, a empresa recebeu nota {score:.1f} (grau {grade}). "
        text += f"O destaque positivo e {CATEGORY_NAMES[best]} ({cat_scores[best]:.0f}/100), "
        text += f"enquanto {CATEGORY_NAMES[worst]} ({cat_scores[worst]:.0f}/100) e o ponto mais fraco. "

        if score >= 70:
            text += "No geral, a empresa apresenta fundamentos solidos para este perfil."
        elif score >= 50:
            text += "A empresa apresenta fundamentos razoaveis, com pontos de atencao."
        else:
            text += "A empresa apresenta riscos significativos para este perfil de investidor."

        return text


def _normalize(value: Optional[float], metric: str) -> float:
    if value is None:
        return 50.0
    worst, best = BENCHMARKS.get(metric, (0, 100))
    if worst == best:
        return 50.0
    normalized = (value - worst) / (best - worst) * 100
    return max(0.0, min(100.0, normalized))


def _weighted_sum(scores: Dict[str, float], weights: Dict[str, float]) -> float:
    return sum(weights.get(k, 0) * v for k, v in scores.items())


def _score_to_grade(score: float) -> str:
    if score >= 90:
        return "A+"
    if score >= 80:
        return "A"
    if score >= 70:
        return "B+"
    if score >= 60:
        return "B"
    if score >= 50:
        return "C+"
    if score >= 40:
        return "C"
    if score >= 30:
        return "D"
    return "E"
