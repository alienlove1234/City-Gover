from fastapi import APIRouter

from app.schemas.raw_text import DemandMappingResult, RawTextInput
from app.services.classify.demand_mapper import map_raw_text_to_demand

router = APIRouter()


@router.post("/map", response_model=DemandMappingResult)
def map_raw_text(payload: RawTextInput) -> DemandMappingResult:
    return map_raw_text_to_demand(
        text=payload.text,
        source_platform=payload.source_platform,
        publish_time=payload.publish_time,
    )
