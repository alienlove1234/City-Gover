"""
需求补全与规范化（对应论文中的 D* = f2(D0, K)）。
对第一轮解析结果中的空字段，结合知识库 + 大模型进行补全。
"""
from typing import List, Optional

from app.config.constants import GOVERNANCE_KNOWLEDGE_BASE
from app.schemas.demand import StructuredDemand
from app.services.llm.client import LLMClient
from app.services.llm.prompts import build_demand_completion_prompt
from app.services.llm.response_parser import parse_json_response


VALID_SOURCES = set(GOVERNANCE_KNOWLEDGE_BASE["sources"])


def _unique_keep_order(items: List[str]) -> List[str]:
    seen = set()
    result = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            result.append(item)
    return result


def get_empty_fields(demand: StructuredDemand) -> List[str]:
    """返回所有空字段的名称列表"""
    d = demand.model_dump()
    return [k for k, v in d.items() if not v or (isinstance(v, list) and not v)]


def _is_valid_source(val: str) -> bool:
    """判断一个值是否是合法的数据来源"""
    return val in VALID_SOURCES


def _filter_invalid_sources(sources: List[str]) -> List[str]:
    """只保留合法的数据来源值"""
    return [s for s in sources if _is_valid_source(s)]


def complete_demand(
    client: LLMClient,
    user_text: str,
    initial: StructuredDemand,
    model: str,
    temperature: float = 0.1,
) -> StructuredDemand:
    """
    需求补全函数 f2。
    如果所有字段都已填，直接返回；否则调用 LLM 补全空字段。
    """
    initial_dict = initial.model_dump()
    empty_fields = get_empty_fields(initial)

    # 即使 P 非空，如果包含垃圾值也要清理
    current_p = initial_dict.get("P", [])
    valid_p = _filter_invalid_sources(current_p)
    p_has_junk = len(current_p) != len(valid_p)

    # 需要补全的字段：真正的空字段 + 有垃圾值的 P
    needs_completion = list(empty_fields)
    if p_has_junk:
        # 先把 P 清空，让 completer 重新填
        initial_dict["P"] = []
        if "P" not in needs_completion:
            needs_completion.append("P")

    if not needs_completion:
        return initial

    prompt = build_demand_completion_prompt(user_text, initial_dict, needs_completion)

    try:
        response_text = client.json_chat(prompt=prompt, model=model, temperature=temperature)
        completion = parse_json_response(response_text)

        # 合并补全结果到初始结果中
        merged = initial_dict.copy()
        for field in needs_completion:
            if field not in completion:
                continue
            val = completion[field]
            if not val:
                continue
            if isinstance(val, list):
                cleaned = _unique_keep_order([
                    str(x).strip() for x in val if str(x).strip()
                ])
                if cleaned:
                    merged[field] = cleaned
            else:
                cleaned = str(val).strip()
                if cleaned:
                    merged[field] = cleaned

        result = StructuredDemand(**merged)

    except Exception as exc:
        print(f"[WARN] 需求补全失败，保留初始结果：{exc}")
        result = initial

    # ========== 最后兜底：如果 P 仍然为空或含垃圾值，用默认来源 ==========
    final_p = [s for s in result.P if _is_valid_source(s)]
    if not final_p and result.S:
        # 有场景但没有合法来源，给默认值
        final_p = list(VALID_SOURCES)[:3]  # 取前 3 个默认来源
    elif not final_p:
        final_p = list(VALID_SOURCES)[:3]

    return StructuredDemand(
        B=result.B,
        R=result.R,
        S=result.S,
        O=result.O,
        E=result.E,
        P=final_p,
    )
