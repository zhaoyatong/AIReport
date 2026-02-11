from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ActionCreate(BaseModel):
    project_id: int = Field(..., alias="projectId", ge=1, description="项目ID必须大于0")
    name: str = Field(..., min_length=1, max_length=20, description="行动名称")
    content: str = Field(..., alias="content", description="行动内容")
    action_datetime: Optional[str] = Field(None, alias="datetime", description="行动时间")

    @field_validator("action_datetime")
    @classmethod
    def empty_str_to_none(cls, v):
        """将空字符串转换为 None"""
        if isinstance(v, str) and v.strip() == "":
            return None
        return v

class ActionUpdate(BaseModel):
    action_id: int = Field(..., alias="actionId", ge=1, description="行动ID必须大于0")
    name: str = Field(..., min_length=1, max_length=20, description="行动名称")
    content: str = Field(..., alias="content", description="行动内容")
    action_datetime: Optional[str] = Field(None, alias="datetime", description="行动时间")

    @field_validator("action_datetime")
    @classmethod
    def empty_str_to_none(cls, v):
        """将空字符串转换为 None"""
        if isinstance(v, str) and v.strip() == "":
            return None
        return v