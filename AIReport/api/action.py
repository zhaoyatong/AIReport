from datetime import datetime

from fastapi import APIRouter, Query

from schemas.action_request import ActionCreate, ActionUpdate
from schemas.response import ResponseModel
from typing import Dict, List

from utils.db_helper import DBHelper

router = APIRouter()


@router.get("", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_action_list(
        page_size: int = Query(20, alias="pageSize"),
        page_num: int = Query(1, alias="pageNum"),
        project_id: int = Query(..., alias="projectId", ge=1, description="项目ID必须大于0"),
        name: str = Query("", alias="name")
):
    """
    获取行动列表
    """
    if page_num < 1:
        page_num = 1
    if page_size < 1:
        page_size = 20

    sql = "SELECT * FROM action WHERE project_id = ?"
    if name:
        sql += f" WHERE name LIKE ?"
        params = (project_id, f"%{name}%")
    else:
        params = (project_id,)

    sql += " ORDER BY action_time DESC"
    sql += f" LIMIT {page_size} OFFSET {(page_num - 1) * page_size}"

    data = await DBHelper.execute(sql, params)

    return ResponseModel(
        data=data
    )


@router.post("", response_model=ResponseModel[Dict], response_model_exclude_none=True)
async def create_action(
        action_info: ActionCreate
):
    """
    创建行动
    """
    if not action_info.action_datetime:
        action_info.action_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    sql = "INSERT INTO action (project_id, name, content, action_time) VALUES (?, ?, ?, ?)"
    params = (action_info.project_id, action_info.name, action_info.content, action_info.action_datetime)

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="创建行动成功"
    )


@router.put("", response_model=ResponseModel[Dict], response_model_exclude_none=True)
async def update_action(
    action_info:ActionUpdate
):
    """
    更新行动
    """
    if not action_info.action_datetime:
        action_info.action_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sql = "UPDATE action SET name=?, content=?, action_time=? WHERE id=?"
    params = (action_info.name, action_info.content, action_info.action_datetime, action_info.action_id)

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="更新行动成功"
    )


@router.delete("/{action_id}", response_model=ResponseModel[Dict], response_model_exclude_none=True)
async def delete_action(action_id: int):
    """
    删除行动
    """
    sql = "DELETE FROM action WHERE id=?"
    params = (action_id,)

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="删除行动成功"
    )
