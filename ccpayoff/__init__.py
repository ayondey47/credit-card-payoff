"""Credit-card payoff: months-to-clear, required payment, and minimum-payment trap."""
from .payoff import (
    monthly_rate,
    months_to_payoff,
    payment_for_months,
    simulate_minimum,
    compare,
)

__all__ = [
    "monthly_rate",
    "months_to_payoff",
    "payment_for_months",
    "simulate_minimum",
    "compare",
]
