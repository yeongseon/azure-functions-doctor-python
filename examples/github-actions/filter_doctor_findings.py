"""Display selected Doctor JSON findings without changing the validation gate."""

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("rule_id", nargs="+", help="Stable rule IDs to display")
    args = parser.parse_args()

    report = json.loads(args.report.read_text(encoding="utf-8"))
    selected = [
        {
            "category": section["category"],
            "rule_id": item["rule_id"],
            "status": item["status"],
            "value": item["value"],
        }
        for section in report["results"]
        for item in section["items"]
        if item["rule_id"] in args.rule_id and item["status"] in {"warn", "fail"}
    ]
    print(json.dumps(selected, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
