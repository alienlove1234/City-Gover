import argparse
import json

from app.services.demand.parser import parse_demand_text
from app.services.demand.task_generator import generate_collect_tasks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, help="自然语言治理需求")
    args = parser.parse_args()

    demand = parse_demand_text(args.text)
    tasks = generate_collect_tasks(args.text, demand)
    print(json.dumps(tasks.model_dump(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
