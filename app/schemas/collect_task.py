from typing import List

from pydantic import BaseModel, Field


class CollectTaskItem(BaseModel):
    source: str = Field(..., description="目标平台")
    query: str = Field(..., description="查询表达")
    scenario: str = Field(..., description="治理场景")
    region: str = Field(default="", description="行政区域")
    objects: List[str] = Field(default_factory=list, description="治理对象")
    event_types: List[str] = Field(default_factory=list, description="事件类型")


class CollectTaskBundle(BaseModel):
    demand_text: str = Field(..., description="原始需求表达")
    tasks: List[CollectTaskItem] = Field(default_factory=list, description="采集任务列表")
