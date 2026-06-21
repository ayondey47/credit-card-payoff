"""Credit-card revolving-balance payoff calculations.

Interest accrues monthly at ``apr / 12`` on the outstanding balance. Two payment
strategies are modelled:

* Fixed payment -- a constant dollar amount each month. If that amount does not
  exceed the first month's interest, the balance never falls and the loan is
  un-payable (raised as an error).
* Minimum payment -- the classic ``max(floor, percent * balance)`` rule that
  shrinks as the balance falls, dramatically stretching payoff time and interest
  (the "minimum-payment trap").

All schedules are simulated month by month so the final partial payment and
rounding are handled exactly. Pure standard library.
"""
from __future__ import annotations

from typing import Callable

_MAX_MONTHS = 1200  # 100 years; guards against non-amortizing inputs


def monthly_rate(apr: float) -> float:
    if apr < 0:
        raise ValueError("apr must be non-negative")
    return apr / 12.0


def _simulate(balance: float, apr: float,
              payment_fn: Callable[[float], float]) -> dict:
    if balance <= 0:
        raise ValueError("balance must be positive")
    r = monthly_rate(apr)
    months = 0
    total_interest = 0.0
    total_paid = 0.0
    bal = balance

    while bal > 1e-9:
        months += 1
        if months > _MAX_MONTHS:
            raise ValueError("payment too low - balance never pays off")
        interest = bal * r
        payment = payment_fn(bal)
        # cannot pay more than balance + this month's interest
        payment = min(payment, bal + interest)
        if payment <= interest + 1e-12 and bal + interest > payment + 1e-9:
            raise ValueError("payment too low - balance never pays off")
        principal = payment - interest
        bal = bal + interest - payment
        total_interest += interest
        total_paid += payment

    return {
        "months": months,
        "years": round(months / 12, 2),
        "total_interest": round(total_interest, 2),
        "total_paid": round(total_paid, 2),
    }


def months_to_payoff(balance: float, apr: float, payment: float) -> dict:
    """Payoff schedule for a constant monthly payment."""
    if payment <= 0:
        raise ValueError("payment must be positive")
    return _simulate(balance, apr, lambda bal: payment)


def payment_for_months(balance: float, apr: float, months: int) -> float:
    """Constant payment that clears the balance in exactly ``months`` months."""
    if balance <= 0:
        raise ValueError("balance must be positive")
    if months <= 0:
        raise ValueError("months must be positive")
    r = monthly_rate(apr)
    if r == 0:
        return balance / months
    return balance * r / (1 - (1 + r) ** (-months))


def simulate_minimum(balance: float, apr: float, percent: float = 0.01,
                     floor: float = 25.0) -> dict:
    """Minimum-payment schedule: pay max(floor, percent*balance) + interest.

    The percentage applies to principal and the month's interest is added on top
    (a common card-issuer formulation), so payments always cover interest and the
    balance strictly declines.
    """
    if not 0 < percent <= 1:
        raise ValueError("percent must be in (0, 1]")
    if floor <= 0:
        raise ValueError("floor must be positive")
    r = monthly_rate(apr)

    def pay(bal: float) -> float:
        interest = bal * r
        return max(floor, percent * bal) + interest

    return _simulate(balance, apr, pay)


def compare(balance: float, apr: float, fixed_payment: float,
            percent: float = 0.01, floor: float = 25.0) -> dict:
    """Fixed-payment vs minimum-payment side by side."""
    return {
        "fixed": months_to_payoff(balance, apr, fixed_payment),
        "minimum": simulate_minimum(balance, apr, percent, floor),
    }
