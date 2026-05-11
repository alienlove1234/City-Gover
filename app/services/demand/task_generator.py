from app.config.constants import GOVERNANCE_SCHEMA
from app.schemas.collect_task import CollectTaskBundle, CollectTaskItem
from app.schemas.demand import StructuredDemand


def _default_landmark(region: str) -> str:
    return region if region else "本地"


def _default_object_variant(objects: list[str]) -> str:
    return objects[0] if objects else "相关地点"


def generate_collect_tasks(demand_text: str, demand: StructuredDemand) -> CollectTaskBundle:
    tasks: list[CollectTaskItem] = []
    region = demand.R
    scenario = demand.S
    objects = demand.O
    event_types = demand.E

    for source in demand.P:
        if source == "新闻媒体":
            query = f"{region} {' '.join(objects)} {' '.join(event_types)}".strip()
        elif source == "问政/政务留言":
            query = f"{region} {' '.join(event_types)} {' '.join(objects)}".strip()
        elif source == "社交文本":
            query = f"{_default_landmark(region)} {' '.join(event_types)} {_default_object_variant(objects)}".strip()
        else:
            query = f"{region} {' '.join(objects)} {' '.join(event_types)}".strip()

        tasks.append(
            CollectTaskItem(
                source=source,
                query=query,
                scenario=scenario,
                region=region,
                objects=objects,
                event_types=event_types,
            )
        )

    return CollectTaskBundle(demand_text=demand_text, tasks=tasks)
