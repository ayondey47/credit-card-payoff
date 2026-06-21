# credit-card-payoff

![tests](https://github.com/ayondey47/credit-card-payoff/actions/workflows/tests.yml/badge.svg)

Credit-card revolving-balance payoff calculator: months-to-clear for a fixed
payment, the payment needed to clear by a target date, and a simulation of the
**minimum-payment trap**. Pure Python standard library, no dependencies.

## What it computes

- **Fixed payment** — months, years, total interest, and total paid for a
  constant monthly payment. If the payment doesn't exceed the first month's
  interest, the balance never falls and the tool raises an error.
- **Target payoff** — the constant payment that clears the balance in exactly
  *N* months (standard amortization formula).
- **Minimum payment** — `max(floor, percent · balance) + interest`, which shrinks
  as the balance falls, stretching payoff time and interest dramatically.

Interest accrues monthly at `apr / 12`, and every schedule is simulated month by
month so the final partial payment is exact.

## Usage

```bash
python cli.py --balance 5000 --apr 0.22 --payment 200
python cli.py --balance 5000 --apr 0.22 --payment 250 --compare
python cli.py --balance 5000 --apr 0.22 --target-months 24
```

```python
from ccpayoff import months_to_payoff, payment_for_months, compare

months_to_payoff(5000, 0.22, 200)        # {'months': ..., 'total_interest': ...}
payment_for_months(5000, 0.22, 24)       # monthly payment to clear in 2 years
compare(5000, 0.22, 250)                 # fixed vs minimum-payment trap
```

## Tests

```bash
python -m pytest -q
```

Covers the zero-APR case, interest accrual, faster-payment-clears-sooner, the
below-interest rejection, the target-payment round-trip, and that the
minimum-payment schedule is strictly slower and costlier than a fixed payment.

## License

MIT © Ayon Dey
