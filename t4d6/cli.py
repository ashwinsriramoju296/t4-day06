"""CLI for Track 4 Day 6 deployment proofs."""

from __future__ import annotations

import argparse
import json

from . import churnguard, stayguard, turboguard


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="t4d6.cli")
    sub = parser.add_subparsers(dest="product", required=True)

    p1 = sub.add_parser("turboguard")
    p1.add_argument("--data", required=True)
    p1.add_argument("--record", required=True)
    p1.add_argument("--rank", action="store_true", help="treat --record as a JSON list of fleet records")

    p2 = sub.add_parser("churnguard")
    p2.add_argument("--data", required=True)
    p2.add_argument("--client", required=True)

    p3 = sub.add_parser("stayguard")
    p3.add_argument("--data", required=True)
    p3.add_argument("--booking", required=True)

    args = parser.parse_args(argv)
    try:
        if args.product == "turboguard":
            model = turboguard.TurboGuardModel.from_csv(args.data)
            payload = json.loads(args.record)
            result = model.rank_fleet(payload) if args.rank else model.predict(payload)
        elif args.product == "churnguard":
            model = churnguard.ChurnGuardModel.from_csv(args.data)
            result = model.predict(json.loads(args.client))
        else:
            model = stayguard.StayGuardModel.from_csv(args.data)
            result = model.predict(json.loads(args.booking))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
