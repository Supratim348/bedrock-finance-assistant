"""Deterministic finance calculators.

The LLM calls these as tools so numbers are computed in code, not guessed.
"""


def _positive(name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than 0")


def compound_interest(principal: float, annual_rate_pct: float, years: float,
                      compounds_per_year: int = 12) -> dict:
    """Future value: A = P * (1 + r/n) ** (n*t)."""
    _positive("principal", principal)
    _positive("years", years)
    _positive("compounds_per_year", compounds_per_year)
    if annual_rate_pct < 0:
        raise ValueError("annual_rate_pct cannot be negative")

    r = annual_rate_pct / 100
    final = principal * (1 + r / compounds_per_year) ** (compounds_per_year * years)
    return {
        "final_amount": round(final, 2),
        "total_interest": round(final - principal, 2),
    }


def loan_emi(principal: float, annual_rate_pct: float, months: int) -> dict:
    """Monthly installment: P*r*(1+r)^n / ((1+r)^n - 1), r = monthly rate."""
    _positive("principal", principal)
    _positive("months", months)
    if annual_rate_pct < 0:
        raise ValueError("annual_rate_pct cannot be negative")

    r = annual_rate_pct / 12 / 100
    if r == 0:
        emi = principal / months
    else:
        growth = (1 + r) ** months
        emi = principal * r * growth / (growth - 1)
    total = emi * months
    return {
        "monthly_emi": round(emi, 2),
        "total_payment": round(total, 2),
        "total_interest": round(total - principal, 2),
    }


def budget_50_30_20(monthly_income: float) -> dict:
    """50% needs, 30% wants, 20% savings/debt repayment."""
    _positive("monthly_income", monthly_income)
    return {
        "needs": round(monthly_income * 0.5, 2),
        "wants": round(monthly_income * 0.3, 2),
        "savings": round(monthly_income * 0.2, 2),
    }
