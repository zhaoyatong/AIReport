from pydantic import BaseModel, Field


class AssistantRequest(BaseModel):
    role: str = Field(..., description="角色，user：用户，assistant：AI助手")
    text: str = Field(..., description="具体内容")
