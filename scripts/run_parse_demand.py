import argparse
import json

from app.services.demand.parser import parse_demand_text


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, help="自然语言治理需求")
    args = parser.parse_args()
    result = parse_demand_text(args.text)
    print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
