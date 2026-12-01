import pytest

from finance_assistant import calculators as c


def test_compound_interest_annual():
    r = c.compound_interest(1000, 10, 1, compounds_per_year=1)
    assert r["final_amount"] == 1100.00
    assert r["total_interest"] == 100.00


def test_loan_emi_known_value():
    assert c.loan_emi(100000, 12, 12)["monthly_emi"] == 8884.88


def test_loan_emi_zero_rate():
    assert c.loan_emi(12000, 0, 12)["monthly_emi"] == 1000.00


def test_budget_split():
    assert c.budget_50_30_20(50000) == {"needs": 25000.0, "wants": 15000.0, "savings": 10000.0}


def test_invalid_inputs():
    with pytest.raises(ValueError):
        c.loan_emi(-1, 5, 12)
    with pytest.raises(ValueError):
        c.compound_interest(1000, -2, 1)
