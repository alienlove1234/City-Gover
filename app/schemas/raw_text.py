from typing import List

from pydantic import BaseModel, Field


class RawTextInput(BaseModel):
    text: str = Field(..., description="采集到的原始文本")
    source_platform: str = Field(default="", description="来源平台")
    publish_time: str = Field(default="", description="发布时间")


class DemandMappingResult(BaseModel):
    original_text: str = Field(..., description="原始文本")
    source_platform: str = Field(default="", description="来源平台")
    publish_time: str = Field(default="", description="发布时间")
    administrative_region: str = Field(default="", description="行政区域")
    governance_scenario: str = Field(default="", description="治理场景")
    governance_object: List[str] = Field(default_factory=list, description="治理对象")
    event_type: List[str] = Field(default_factory=list, description="事件类型")
    business_departments: List[str] = Field(default_factory=list, description="业务部门")
