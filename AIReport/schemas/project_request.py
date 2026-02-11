from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=20, description="项目名")
    status: int = Field(0, description="项目状态")
    start_date: str = Field(None, description="开始日期")
    end_date: str = Field(None, description="结束日期")
    role: Optional[str] = Field(None, max_length=10, description="角色")
    bg_req: str = Field(..., description="背景需求")
    outcome: Optional[str] = Field(None, description="成果")
    review: Optional[str] = Field(None, description="复盘")
    plan: Optional[str] = Field(None, description="计划")

    @field_validator(
        "start_date", "end_date", "role",
        "outcome", "review", "plan"
    )
    @classmethod
    def empty_str_to_none(cls, v):
        """将空字符串转换为 None"""
        if isinstance(v, str) and v.strip() == "":
            return None
        return v


class ProjectUpdate(BaseModel):
    id: int = Field(..., description="项目ID", alias="id")
    name: str = Field(..., min_length=3, max_length=20, description="项目名")
    status: int = Field(0, description="项目状态")
    start_date: str = Field(None, description="开始日期")
    end_date: str = Field(None, description="结束日期")
    role: Optional[str] = Field(None, max_length=10, description="角色")
    bg_req: str = Field(..., description="背景需求")
    outcome: Optional[str] = Field(None, description="成果")
    review: Optional[str] = Field(None, description="复盘")
    plan: Optional[str] = Field(None, description="计划")

    @field_validator(
        "start_date", "end_date", "role",
        "outcome", "review", "plan"
    )
    @classmethod
    def empty_str_to_none(cls, v):
        """将空字符串转换为 None"""
        if isinstance(v, str) and v.strip() == "":
            return None
        return v


class ProjectDetail(BaseModel):
    id: int = Field(..., description="项目ID", alias="id")

class ProjectDelete(BaseModel):
    id: int = Field(..., description="项目ID", alias="id")