from app.config.settings import settings
from app.schemas.raw_text import DemandMappingResult
from app.services.llm.client import get_llm_client
from app.services.llm.prompts import build_raw_text_mapping_prompt
from app.services.llm.response_parser import parse_json_response


def map_raw_text_to_demand(text: str, source_platform: str = "", publish_time: str = "") -> DemandMappingResult:
    client = get_llm_client()
    prompt = build_raw_text_mapping_prompt(text=text, source_platform=source_platform, publish_time=publish_time)
    response_text = client.json_chat(prompt=prompt, model=settings.deepseek_model, temperature=settings.llm_temperature)
    raw = parse_json_response(response_text)
    return DemandMappingResult(
        original_text=text,
        source_platform=source_platform,
        publish_time=publish_time,
        administrative_region=str(raw.get("administrative_region", "") or "").strip(),
        governance_scenario=str(raw.get("governance_scenario", "") or "").strip(),
        governance_object=[str(x).strip() for x in raw.get("governance_object", []) if str(x).strip()],
        event_type=[str(x).strip() for x in raw.get("event_type", []) if str(x).strip()],
        business_departments=[str(x).strip() for x in raw.get("business_departments", []) if str(x).strip()],
    )
