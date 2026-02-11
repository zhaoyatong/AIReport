from typing import List

from pydantic import BaseModel


class DataProcessorOutput(BaseModel):
    project_name: str  # 项目名
    role: str  # 我的角色
    bg_req: str  # 项目背景
    outcome: str  # 项目成果
    review: str  # 项目复盘
    plan: str  # 项目未来计划
    action: List[str]  # 我的主要工作内容（我的行动）

class DataRaterOutput(BaseModel):
    project_name: str  # 项目名
    rate: int  # 占比