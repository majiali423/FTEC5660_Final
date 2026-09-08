"""Deterministic financial lookup and calculator tools."""

from langchain_core.tools import tool

from .data import INDUSTRY_AVERAGES, NOVATECH_FINANCIALS


@tool
def get_financial_metric(metric: str) -> str:
    """Retrieve a specific NovaTech Corp financial metric by key name.
    Available keys: revenue_2024, revenue_2023, net_income_2024, net_income_2023,
    eps_2024, eps_2023, stock_price, pe_ratio, pb_ratio, operating_margin_2024,
    operating_margin_2023, debt_to_equity, cash, total_assets, roe."""
    key = metric.lower().strip()
    if key in NOVATECH_FINANCIALS:
        return f"{key} = {NOVATECH_FINANCIALS[key]}"
    return f"Metric '{metric}' not found. Available: {list(NOVATECH_FINANCIALS.keys())}"


@tool
def calculate_growth_rate(current: float, previous: float) -> str:
    """Calculate the year-over-year percentage growth rate."""
    if previous == 0:
        return "Error: previous value cannot be zero."
    growth = (current - previous) / previous * 100
    return f"Growth rate: {growth:.2f}% (from {previous} to {current})"


@tool
def calculate_pe_ratio(price: float, eps: float) -> str:
    """Calculate the Price-to-Earnings (P/E) ratio."""
    if eps == 0:
        return "Error: EPS cannot be zero."
    pe = price / eps
    return f"P/E ratio: {pe:.2f}x (price={price}, eps={eps})"


@tool
def compare_to_industry(metric: str, value: float) -> str:
    """Compare a NovaTech metric value to the FinTech industry average.
    Supported metrics: pe_ratio, debt_to_equity, peg_ratio, operating_margin, revenue_growth."""
    key = metric.lower().strip()
    if key not in INDUSTRY_AVERAGES:
        return f"Industry average for '{metric}' not available."
    avg = INDUSTRY_AVERAGES[key]
    diff = value - avg
    direction = "above" if diff > 0 else "below"
    return (
        f"NovaTech {key}: {value:.2f} vs industry average: {avg:.2f} "
        f"({abs(diff):.2f} {direction} average)"
    )


FINANCIAL_TOOLS = [
    get_financial_metric,
    calculate_growth_rate,
    calculate_pe_ratio,
    compare_to_industry,
]
