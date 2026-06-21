import pytest

from ccpayoff import (
    monthly_rate, months_to_payoff, payment_for_months, simulate_minimum, compare,
)


def test_monthly_rate():
    assert monthly_rate(0.24) == pytest.approx(0.02)
    with pytest.raises(ValueError):
        monthly_rate(-0.1)


def test_zero_apr_simple_division():
    # no interest: 1200 / 100 = 12 months exactly
    r = months_to_payoff(1200, 0.0, 100)
    assert r["months"] == 12
    assert r["total_interest"] == 0.0
    assert r["total_paid"] == pytest.approx(1200.0)


def test_payoff_accrues_interest():
    r = months_to_payoff(5000, 0.22, 200)
    assert r["total_interest"] > 0
    assert r["total_paid"] == pytest.approx(5000 + r["total_interest"], abs=0.05)


def test_higher_payment_pays_faster():
    slow = months_to_payoff(5000, 0.22, 150)
    fast = months_to_payoff(5000, 0.22, 300)
    assert fast["months"] < slow["months"]
    assert fast["total_interest"] < slow["total_interest"]


def test_payment_below_interest_rejected():
    # 5000 @ 22% -> first month interest ~91.67; paying 50 never clears
    with pytest.raises(ValueError):
        months_to_payoff(5000, 0.22, 50)


def test_payment_for_months_round_trips():
    pay = payment_for_months(5000, 0.22, 24)
    r = months_to_payoff(5000, 0.22, pay)
    assert r["months"] == 24


def test_payment_for_months_zero_apr():
    assert payment_for_months(1200, 0.0, 12) == pytest.approx(100.0)


def test_minimum_payment_trap_is_slower():
    # the minimum-payment schedule takes far longer and costs more than a
    # reasonable fixed payment
    fixed = months_to_payoff(5000, 0.22, 250)
    minimum = simulate_minimum(5000, 0.22, percent=0.01, floor=25)
    assert minimum["months"] > fixed["months"]
    assert minimum["total_interest"] > fixed["total_interest"]


def test_minimum_payment_eventually_clears():
    r = simulate_minimum(3000, 0.20, percent=0.01, floor=25)
    assert r["months"] < 1200
    assert r["total_paid"] > 3000


def test_compare_returns_both():
    c = compare(5000, 0.22, 250)
    assert "fixed" in c and "minimum" in c
    assert c["minimum"]["months"] > c["fixed"]["months"]


def test_validation():
    with pytest.raises(ValueError):
        months_to_payoff(-100, 0.2, 50)
    with pytest.raises(ValueError):
        months_to_payoff(100, 0.2, 0)
    with pytest.raises(ValueError):
        simulate_minimum(100, 0.2, percent=0)
    with pytest.raises(ValueError):
        payment_for_months(100, 0.2, 0)
