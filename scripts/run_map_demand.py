import argparse
import json

from app.services.classify.demand_mapper import map_raw_text_to_demand


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, help="采集到的原始文本")
    parser.add_argument("--source-platform", default="", help="来源平台")
    parser.add_argument("--publish-time", default="", help="发布时间")
    args = parser.parse_args()

    result = map_raw_text_to_demand(
        text=args.text,
        source_platform=args.source_platform,
        publish_time=args.publish_time,
    )
    print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
