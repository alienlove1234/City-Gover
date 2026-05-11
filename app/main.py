from fastapi import FastAPI

from app.api.routes.collect import router as collect_router
from app.api.routes.demand import router as demand_router

app = FastAPI(title="Urban Governance Demand System", version="0.1.0")

app.include_router(demand_router, prefix="/api/demand", tags=["demand"])
app.include_router(collect_router, prefix="/api/collect", tags=["collect"])


@app.get("/")
def healthcheck() -> dict:
    return {"status": "ok", "message": "research content 1 service is running"}
