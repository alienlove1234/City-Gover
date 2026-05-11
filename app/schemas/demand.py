from typing import List

from pydantic import BaseModel, Field


class DemandInput(BaseModel):
    text: str = Field(..., description="用户自然语言治理需求")


class StructuredDemand(BaseModel):
    B: List[str] = Field(default_factory=list, description="业务部门")
    R: str = Field(default="", description="行政区域")
    S: str = Field(default="", description="治理场景")
    O: List[str] = Field(default_factory=list, description="治理对象")
    E: List[str] = Field(default_factory=list, description="事件类型")
    P: List[str] = Field(default_factory=list, description="数据来源")
