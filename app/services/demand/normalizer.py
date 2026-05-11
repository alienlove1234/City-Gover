from typing import Any, Dict, List

from app.config.constants import GOVERNANCE_SCHEMA
from app.schemas.demand import StructuredDemand


def _unique_keep_order(items: List[str]) -> List[str]:
    seen = set()
    result = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            result.append(item)
    return result


def normalize_demand(raw: Dict[str, Any]) -> StructuredDemand:
    """
    对 LLM 原始输出做格式清洗（不丢弃任何有效值）。
    对应论文中的 D0 = f1(U) 输出，后续由 completer 做补全。
    """
    scenario = str(raw.get("S", "") or "").strip()
    region = str(raw.get("R", "") or "").strip()

    # 只做格式清洗，不做严格过滤（保留模型输出的所有值）
    departments = _unique_keep_order([
        str(x).strip() for x in raw.get("B", []) if str(x).strip()
    ])
    objects = _unique_keep_order([
        str(x).strip() for x in raw.get("O", []) if str(x).strip()
    ])
    event_types = _unique_keep_order([
        str(x).strip() for x in raw.get("E", []) if str(x).strip()
    ])
    sources = _unique_keep_order([
        str(x).strip() for x in raw.get("P", []) if str(x).strip()
    ])

    return StructuredDemand(B=departments, R=region, S=scenario, O=objects, E=event_types, P=sources)
