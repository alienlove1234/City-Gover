from fastapi import APIRouter

from app.schemas.collect_task import CollectTaskBundle
from app.schemas.demand import DemandInput, StructuredDemand
from app.services.demand.parser import parse_demand_text
from app.services.demand.task_generator import generate_collect_tasks

router = APIRouter()


@router.post("/parse", response_model=StructuredDemand)
def parse_demand(payload: DemandInput) -> StructuredDemand:
    return parse_demand_text(payload.text)


@router.post("/tasks", response_model=CollectTaskBundle)
def generate_tasks(payload: DemandInput) -> CollectTaskBundle:
    demand = parse_demand_text(payload.text)
    return generate_collect_tasks(payload.text, demand)
