#!/usr/bin/env python3
"""Credit-card payoff calculator.

Examples:
    python cli.py --balance 5000 --apr 0.22 --payment 200
    python cli.py --balance 5000 --apr 0.22 --payment 200 --compare
    python cli.py --balance 5000 --apr 0.22 --target-months 24
"""
import argparse
import json

from ccpayoff import months_to_payoff, payment_for_months, compare


def main(argv=None):
    p = argparse.ArgumentParser(description="Credit-card payoff calculator.")
    p.add_argument("--balance", type=float, required=True)
    p.add_argument("--apr", type=float, required=True, help="annual rate, e.g. 0.22")
    p.add_argument("--payment", type=float, help="fixed monthly payment")
    p.add_argument("--target-months", type=int,
                   help="solve for the payment to clear in N months")
    p.add_argument("--percent", type=float, default=0.01,
                   help="minimum-payment principal percent (default 1%%)")
    p.add_argument("--floor", type=float, default=25.0,
                   help="minimum-payment floor (default 25)")
    p.add_argument("--compare", action="store_true",
                   help="compare fixed payment vs minimum payment")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    try:
        if args.target_months:
            pay = payment_for_months(args.balance, args.apr, args.target_months)
            out = {"required_payment": round(pay, 2),
                   "target_months": args.target_months}
        elif args.compare:
            if args.payment is None:
                p.error("--compare requires --payment")
            out = compare(args.balance, args.apr, args.payment,
                          args.percent, args.floor)
        elif args.payment is not None:
            out = months_to_payoff(args.balance, args.apr, args.payment)
        else:
            p.error("provide --payment, --compare, or --target-months")
    except ValueError as exc:
        print(f"error: {exc}")
        return 2

    print(json.dumps(out, indent=2) if args.json else _pretty(out))
    return 0


def _pretty(out):
    lines = []
    for k, v in out.items():
        if isinstance(v, dict):
            lines.append(f"{k}:")
            for kk, vv in v.items():
                lines.append(f"  {kk}: {vv}")
        else:
            lines.append(f"{k}: {v}")
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
