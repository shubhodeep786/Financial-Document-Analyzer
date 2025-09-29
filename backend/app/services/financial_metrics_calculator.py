"""
Financial Metrics Calculator Module

This module provides comprehensive financial ratio and metric calculations
for corporate financial analysis, including profitability, liquidity, efficiency,
and risk assessment metrics.
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class FinancialData:
    """Structured financial data extracted from documents"""

    # Revenue components
    total_revenue: Optional[float] = None
    automotive_revenue: Optional[float] = None
    energy_revenue: Optional[float] = None
    services_revenue: Optional[float] = None

    # Cost components
    automotive_cost: Optional[float] = None
    energy_cost: Optional[float] = None
    services_cost: Optional[float] = None
    cost_of_goods_sold: Optional[float] = None
    operating_expenses: Optional[float] = None
    interest_expense: Optional[float] = None

    # Income statement
    gross_profit: Optional[float] = None
    operating_income: Optional[float] = None
    net_income: Optional[float] = None
    ebit: Optional[float] = None
    ebitda: Optional[float] = None

    # Balance sheet
    total_assets: Optional[float] = None
    current_assets: Optional[float] = None
    cash_and_equivalents: Optional[float] = None
    accounts_receivable: Optional[float] = None
    inventory: Optional[float] = None
    current_liabilities: Optional[float] = None
    total_debt: Optional[float] = None
    shareholders_equity: Optional[float] = None
    retained_earnings: Optional[float] = None

    # Cash flow
    operating_cash_flow: Optional[float] = None
    free_cash_flow: Optional[float] = None
    capital_expenditures: Optional[float] = None
    total_debt_payments: Optional[float] = None

    # Operational metrics
    vehicle_deliveries: Optional[float] = None
    production_volume: Optional[float] = None
    installed_capacity: Optional[float] = None
    rd_expenses: Optional[float] = None

    # Market data
    market_cap: Optional[float] = None
    share_price: Optional[float] = None
    shares_outstanding: Optional[float] = None

    # Period comparisons
    prior_period_data: Optional['FinancialData'] = None

    # Additional context
    period_type: str = "quarterly"  # quarterly, annual
    currency: str = "USD"


class FinancialMetricsCalculator:
    """Calculator for comprehensive financial metrics and ratios"""

    def __init__(self, data: FinancialData):
        self.data = data
        self._validate_data()

    def _validate_data(self) -> None:
        """Validate that essential data is available for calculations"""
        # Allow calculations even with minimal data
        pass

    def _safe_divide(self, numerator: Optional[float], denominator: Optional[float], default: float = 0.0) -> float:
        """Safe division that returns default value if denominator is zero or None"""
        if not numerator or not denominator or denominator == 0:
            return default
        return numerator / denominator

    def _calculate_percentage(self, value: Optional[float], total: Optional[float]) -> Optional[float]:
        """Calculate percentage safely"""
        if not value or not total or total == 0:
            return None
        return (value / total) * 100

    # ==================== PROFITABILITY ANALYSIS ====================

    def calculate_gross_margins(self) -> Dict[str, Optional[float]]:
        """Calculate gross margins for different business segments"""
        def safe_margin(revenue: Optional[float], cost: Optional[float]) -> Optional[float]:
            if revenue and cost and revenue > 0:
                return ((revenue - cost) / revenue) * 100
            return None

        return {
            "automotive_gross_margin": safe_margin(self.data.automotive_revenue, self.data.automotive_cost),
            "energy_gross_margin": safe_margin(self.data.energy_revenue, self.data.energy_cost),
            "services_gross_margin": safe_margin(self.data.services_revenue, self.data.services_cost),
            "overall_gross_margin": self._calculate_percentage(self.data.gross_profit, self.data.total_revenue)
        }

    def calculate_operating_efficiency(self) -> Dict[str, Optional[float]]:
        """Calculate operating efficiency metrics"""
        operating_leverage = None
        if (self.data.prior_period_data and
            self.data.total_revenue is not None and
            self.data.prior_period_data.total_revenue is not None and
            self.data.operating_income is not None and
            self.data.prior_period_data.operating_income is not None and
            self.data.prior_period_data.total_revenue > 0):

            revenue_change = self.data.total_revenue - self.data.prior_period_data.total_revenue
            operating_income_change = self.data.operating_income - self.data.prior_period_data.operating_income
            operating_leverage = (operating_income_change / revenue_change) * 100

        return {
            "operating_leverage": operating_leverage,
            "cost_per_vehicle": self._safe_divide(self.data.automotive_cost, self.data.vehicle_deliveries),
            "revenue_per_vehicle": self._safe_divide(self.data.automotive_revenue, self.data.vehicle_deliveries),
            "operating_margin": self._calculate_percentage(self.data.operating_income, self.data.total_revenue),
            "net_margin": self._calculate_percentage(self.data.net_income, self.data.total_revenue)
        }

    def calculate_return_metrics(self) -> Dict[str, Optional[float]]:
        """Calculate return on investment metrics"""
        return {
            "return_on_assets": self._calculate_percentage(self.data.net_income, self.data.total_assets),
            "return_on_equity": self._calculate_percentage(self.data.net_income, self.data.shareholders_equity),
            "asset_turnover": self._safe_divide(self.data.total_revenue, self.data.total_assets),
            "return_on_invested_capital": self.calculate_roic()
        }

    # ==================== LIQUIDITY & CASH FLOW ANALYSIS ====================

    def calculate_liquidity_ratios(self) -> Dict[str, Optional[float]]:
        """Calculate liquidity and working capital metrics"""
        working_capital = None
        if self.data.current_assets and self.data.current_liabilities:
            working_capital = self.data.current_assets - self.data.current_liabilities

        return {
            "working_capital": working_capital,
            "working_capital_ratio": self._safe_divide(self.data.current_assets, self.data.current_liabilities),
            "quick_ratio": self._safe_divide(
                (self.data.current_assets or 0) - (self.data.inventory or 0),
                self.data.current_liabilities
            ),
            "current_ratio": self._safe_divide(self.data.current_assets, self.data.current_liabilities),
            "cash_ratio": self._safe_divide(self.data.cash_and_equivalents, self.data.current_liabilities)
        }

    def calculate_cash_conversion_cycle(self) -> Dict[str, Optional[float]]:
        """Calculate cash conversion cycle components"""
        # Assuming quarterly data (90 days)
        period_days = 90 if self.data.period_type == "quarterly" else 365

        days_sales_outstanding = self._safe_divide(
            self._safe_divide(self.data.accounts_receivable, self.data.total_revenue) * period_days,
            1
        )

        days_inventory_outstanding = self._safe_divide(
            self._safe_divide(self.data.inventory, self.data.cost_of_goods_sold) * period_days,
            1
        )

        # Note: days_payable_outstanding would need accounts_payable data
        days_payable_outstanding = 0  # Placeholder

        cash_conversion_cycle = days_sales_outstanding + days_inventory_outstanding - days_payable_outstanding

        return {
            "days_sales_outstanding": days_sales_outstanding,
            "days_inventory_outstanding": days_inventory_outstanding,
            "days_payable_outstanding": days_payable_outstanding,
            "cash_conversion_cycle": cash_conversion_cycle
        }

    def calculate_cash_flow_metrics(self) -> Dict[str, Optional[float]]:
        """Calculate cash flow efficiency metrics"""
        return {
            "fcf_margin": self._calculate_percentage(self.data.free_cash_flow, self.data.total_revenue),
            "fcf_per_vehicle": self._safe_divide(self.data.free_cash_flow, self.data.vehicle_deliveries),
            "capex_intensity": self._calculate_percentage(self.data.capital_expenditures, self.data.total_revenue),
            "operating_cash_flow_margin": self._calculate_percentage(self.data.operating_cash_flow, self.data.total_revenue)
        }

    # ==================== ADVANCED BUSINESS INTELLIGENCE ====================

    def calculate_growth_analysis(self) -> Dict[str, Optional[float]]:
        """Calculate revenue growth and decomposition"""
        if not self.data.prior_period_data:
            return {"revenue_growth": None, "volume_impact": None, "price_impact": None, "mix_impact": None,
                   "automotive_revenue_growth": None, "energy_revenue_growth": None, "services_revenue_growth": None}

        # Revenue growth
        revenue_growth = None
        if (self.data.total_revenue is not None and
            self.data.prior_period_data.total_revenue is not None and
            self.data.prior_period_data.total_revenue > 0):
            revenue_growth = ((self.data.total_revenue / self.data.prior_period_data.total_revenue) - 1) * 100

        # Growth decomposition (simplified - would need more detailed segment data)
        volume_impact = None
        price_impact = None
        mix_impact = None

        return {
            "revenue_growth": revenue_growth,
            "volume_impact": volume_impact,
            "price_impact": price_impact,
            "mix_impact": mix_impact,
            "automotive_revenue_growth": self._calculate_growth(self.data.automotive_revenue, self.data.prior_period_data.automotive_revenue),
            "energy_revenue_growth": self._calculate_growth(self.data.energy_revenue, self.data.prior_period_data.energy_revenue),
            "services_revenue_growth": self._calculate_growth(self.data.services_revenue, self.data.prior_period_data.services_revenue)
        }

    def _calculate_growth(self, current: Optional[float], prior: Optional[float]) -> Optional[float]:
        """Calculate percentage growth between periods"""
        if not current or not prior or prior == 0:
            return None
        return ((current / prior) - 1) * 100

    # ==================== OPERATIONAL EFFICIENCY METRICS ====================

    def calculate_production_efficiency(self) -> Dict[str, Optional[float]]:
        """Calculate production and operational efficiency metrics"""
        return {
            "capacity_utilization": self._calculate_percentage(self.data.production_volume, self.data.installed_capacity or 0),
            "production_efficiency": self._safe_divide(self.data.vehicle_deliveries, self.data.production_volume),
            "inventory_turnover": self._safe_divide(self.data.cost_of_goods_sold, self.data.inventory),
            "asset_utilization": self._safe_divide(self.data.total_revenue, self.data.total_assets)
        }

    def calculate_capital_efficiency(self) -> Dict[str, Optional[float]]:
        """Calculate capital efficiency metrics"""
        invested_capital = None
        if self.data.total_assets and self.data.cash_and_equivalents and self.data.current_liabilities:
            invested_capital = self.data.total_assets - self.data.cash_and_equivalents - self.data.current_liabilities

        roic = self.calculate_roic()

        return {
            "invested_capital": invested_capital,
            "roic": roic,
            "rd_intensity": self._calculate_percentage(self.data.rd_expenses, self.data.total_revenue),
            "rd_per_vehicle": self._safe_divide(self.data.rd_expenses, self.data.vehicle_deliveries),
            "innovation_investment_ratio": self._calculate_percentage(
                (self.data.rd_expenses or 0) + (self.data.capital_expenditures or 0),
                self.data.total_revenue
            )
        }

    def calculate_roic(self) -> Optional[float]:
        """Calculate Return on Invested Capital"""
        if not self.data.ebit or not self.data.total_assets or not self.data.current_liabilities:
            return None

        # Simplified ROIC calculation (tax-adjusted EBIT / invested capital)
        tax_rate = 0.21  # Assuming 21% tax rate, could be made configurable
        nopat = self.data.ebit * (1 - tax_rate)

        invested_capital = self.data.total_assets - (self.data.current_liabilities or 0)

        if invested_capital == 0:
            return None

        return (nopat / invested_capital) * 100

    # ==================== RISK ASSESSMENT & VALUATION ====================

    def calculate_credit_risk_metrics(self) -> Dict[str, Optional[float]]:
        """Calculate credit risk assessment metrics"""
        return {
            "debt_to_equity": self._safe_divide(self.data.total_debt, self.data.shareholders_equity),
            "interest_coverage": self._safe_divide(self.data.ebit, self.data.interest_expense or 0),
            "debt_service_coverage": self._safe_divide(self.data.operating_cash_flow, self.data.total_debt_payments or 0),
            "debt_to_assets": self._calculate_percentage(self.data.total_debt, self.data.total_assets),
            "equity_multiplier": self._safe_divide(self.data.total_assets, self.data.shareholders_equity)
        }

    def calculate_altman_z_score(self) -> Dict[str, Any]:
        """Calculate Altman Z-Score components and final score"""
        if not self.data.total_assets or self.data.total_assets == 0:
            return {"z_score": None, "z_score_components": {}, "z_score_interpretation": "Unable to calculate"}

        # Altman Z-Score components
        working_capital_to_assets = self._safe_divide(
            (self.data.current_assets or 0) - (self.data.current_liabilities or 0),
            self.data.total_assets
        )

        retained_earnings_to_assets = self._safe_divide(self.data.retained_earnings, self.data.total_assets)

        ebit_to_assets = self._safe_divide(self.data.ebit, self.data.total_assets)

        market_value_equity_to_debt = self._safe_divide(self.data.market_cap, self.data.total_debt)

        sales_to_assets = self._safe_divide(self.data.total_revenue, self.data.total_assets)

        # Calculate Z-Score
        z_score = (
            1.2 * working_capital_to_assets +
            1.4 * retained_earnings_to_assets +
            3.3 * ebit_to_assets +
            0.6 * market_value_equity_to_debt +
            1.0 * sales_to_assets
        )

        return {
            "z_score": z_score,
            "z_score_components": {
                "working_capital_to_assets": working_capital_to_assets,
                "retained_earnings_to_assets": retained_earnings_to_assets,
                "ebit_to_assets": ebit_to_assets,
                "market_value_equity_to_debt": market_value_equity_to_debt,
                "sales_to_assets": sales_to_assets
            },
            "z_score_interpretation": self._interpret_z_score(z_score)
        }

    def _interpret_z_score(self, z_score: Optional[float]) -> str:
        """Interpret Altman Z-Score"""
        if z_score is None:
            return "Unable to calculate"
        elif z_score > 3.0:
            return "Safe zone (low bankruptcy risk)"
        elif z_score > 1.8:
            return "Grey zone (moderate bankruptcy risk)"
        else:
            return "Distress zone (high bankruptcy risk)"

    # ==================== TREND ANALYSIS & FORECASTING ====================

    def calculate_trend_analysis(self) -> Dict[str, Any]:
        """Calculate trend analysis metrics"""
        # This would require historical data series
        # For now, return placeholder structure
        return {
            "revenue_cagr_3yr": None,  # Would need 3 years of data
            "earnings_volatility": None,  # Would need earnings history
            "quarterly_seasonality_index": None,
            "delivery_seasonality": None,
            "revenue_acceleration": None,  # Would need QoQ growth rates
            "margin_trajectory": None  # Would need margin history
        }

    # ==================== MOMENTUM INDICATORS ====================

    def calculate_momentum_indicators(self) -> Dict[str, Optional[float]]:
        """Calculate momentum and acceleration indicators"""
        # These require time series data
        return {
            "revenue_acceleration": None,  # current_qoq_growth - prior_qoq_growth
            "margin_trajectory": None  # current_margin - trailing_4q_avg_margin
        }

    # ==================== MAIN CALCULATION METHOD ====================

    def calculate_all_metrics(self) -> Dict[str, Any]:
        """Calculate all financial metrics and return comprehensive results"""
        return {
            "profitability_analysis": {
                "gross_margins": self.calculate_gross_margins(),
                "operating_efficiency": self.calculate_operating_efficiency(),
                "return_metrics": self.calculate_return_metrics()
            },
            "liquidity_cash_flow": {
                "liquidity_ratios": self.calculate_liquidity_ratios(),
                "cash_conversion_cycle": self.calculate_cash_conversion_cycle(),
                "cash_flow_metrics": self.calculate_cash_flow_metrics()
            },
            "business_intelligence": {
                "growth_analysis": self.calculate_growth_analysis()
            },
            "operational_efficiency": {
                "production_efficiency": self.calculate_production_efficiency(),
                "capital_efficiency": self.calculate_capital_efficiency()
            },
            "risk_valuation": {
                "credit_risk": self.calculate_credit_risk_metrics(),
                "altman_z_score": self.calculate_altman_z_score()
            },
            "trend_forecasting": {
                "trend_analysis": self.calculate_trend_analysis(),
                "momentum_indicators": self.calculate_momentum_indicators()
            },
            "metadata": {
                "calculation_timestamp": datetime.utcnow().isoformat(),
                "data_completeness_score": self._calculate_data_completeness(),
                "period_type": self.data.period_type,
                "currency": self.data.currency
            }
        }

    def _calculate_data_completeness(self) -> float:
        """Calculate data completeness score (0-100)"""
        fields = [
            self.data.total_revenue, self.data.net_income, self.data.total_assets,
            self.data.current_assets, self.data.current_liabilities, self.data.shareholders_equity
        ]
        available_fields = sum(1 for field in fields if field is not None)
        return (available_fields / len(fields)) * 100


def calculate_financial_metrics(financial_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main function to calculate financial metrics from raw financial data

    Args:
        financial_data: Dictionary containing financial data fields

    Returns:
        Dictionary containing all calculated metrics
    """
    # Convert dict to FinancialData object
    data = FinancialData(**financial_data)

    # Create calculator and compute all metrics
    calculator = FinancialMetricsCalculator(data)

    try:
        return calculator.calculate_all_metrics()
    except Exception as e:
        return {
            "error": f"Failed to calculate metrics: {str(e)}",
            "metadata": {
                "calculation_timestamp": datetime.utcnow().isoformat(),
                "error_type": type(e).__name__
            }
        }