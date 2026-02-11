from typing import Optional, List, Literal

from pydantic import BaseModel, Field


class ReportOutlineGenerate(BaseModel):
    name: str = Field(..., min_length=3, max_length=20, description="报告名")
    type_id: int = Field(..., alias="typeID", ge=1, description="类型ID")
    start_date: str = Field(..., description="开始时间")
    end_date: str = Field(..., description="开始时间")
    style_id: Optional[int] = Field(None, alias="styleID", ge=1, description="报告风格ID")
    project_id: Optional[List[int]] = Field(None, alias="projectID", description="重点项目ID")


class ReportGenerate(BaseModel):
    report_id: int = Field(..., alias="reportID", ge=1, description="报告ID")
    outline: str = Field(..., description="大纲")


class Export(BaseModel):
    report_id: int = Field(..., alias="reportID", ge=1, description="报告ID")
    # export_type: str = Field(..., description="导出类型")

class ReportUpdate(BaseModel):
    report_id: int = Field(..., alias="reportID", ge=1, description="报告ID")
    content: str = Field(..., description="报告内容")
