import json

from app.config.settings import settings
from app.schemas.demand import StructuredDemand
from app.services.demand.completer import complete_demand
from app.services.demand.normalizer import normalize_demand
from app.services.llm.client import get_llm_client
from app.services.llm.prompts import build_demand_parse_prompt
from app.services.llm.response_parser import parse_json_response


def parse_demand_text(
    text: str,
    enable_completion: bool = True,
) -> StructuredDemand:
    """
    研究内容一核心函数：
      f1: 用 LLM 从自然语言中提取结构化需求
      normalize: 格式清洗
      f2: 对空字段做知识库约束下的补全（可关闭）
    """
    client = get_llm_client()

    # --- f1: 第一轮解析 ---
    prompt = build_demand_parse_prompt(text)
    response_text = client.json_chat(
        prompt=prompt,
        model=settings.deepseek_model,
        temperature=settings.llm_temperature,
    )
    raw = parse_json_response(response_text)
    demand = normalize_demand(raw)

    # --- f2: 空字段补全 ---
    if enable_completion:
        demand = complete_demand(
            client=client,
            user_text=text,
            initial=demand,
            model=settings.deepseek_model,
            temperature=min(settings.llm_temperature + 0.1, 0.3),
        )

    return demand


def parse_demand_text_debug(text: str) -> str:
    demand = parse_demand_text(text)
    return json.dumps(demand.model_dump(), ensure_ascii=False, indent=2)
