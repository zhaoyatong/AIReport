from typing import List

from fastapi import APIRouter, Query, Request

from schemas.project_request import ProjectCreate, ProjectUpdate, ProjectDelete, ProjectDetail
from schemas.response import ResponseModel, ResponseCode
from utils.db_helper import DBHelper

router = APIRouter()


@router.get("", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_project_list(
        request: Request,
        name: str = Query("", alias="name"),
        status: int = Query(-1, alias="status"),
        date: str = Query("", alias="date")
):
    """
    获取项目列表
    """

    sql = "SELECT id,name,status,start_date,end_date FROM project WHERE deleted=0 AND user_id=?"

    params = [request.state.user["id"]]
    if name:
        sql += f" AND name LIKE ?"
        params.append(f"%{name}%")
    if status >= 0:
        sql += f" AND status=?"
        params.append(status)
    if date:
        sql += f" AND start_date<=? AND end_data>=? "
        params.append(date)

    sql += """
        ORDER BY CASE 
            WHEN status = 1 THEN 0
            WHEN status = 2 THEN 1  
            WHEN status = 0 THEN 2
                ELSE 4
            END ASC
        """

    data = await DBHelper.execute(sql, tuple(params))

    return ResponseModel(
        data=data
    )


@router.get("/{project_id}", response_model=ResponseModel, response_model_exclude_none=True)
async def get_project_detail(
        request: Request,
        project_id: int
):
    """
    获取项目详情
    """

    sql = "SELECT * FROM project WHERE deleted=0 AND user_id=? AND id=?"

    params = [request.state.user["id"]]
    params.append(project_id)

    data = await DBHelper.execute(sql, tuple(params))
    if len(data) == 0:
        return ResponseModel(
            message="项目不存在",
            success=False,
            code=ResponseCode.NotFound
        )
    data = data[0]

    return ResponseModel(
        data=data
    )


@router.post("", response_model=ResponseModel, response_model_exclude_none=True)
async def create_project(
        request: Request,
        project_info: ProjectCreate
):
    """
    创建项目
    """
    if project_info.status == 1 and not project_info.start_date:
        return ResponseModel(
            message="项目状态为进行中时，开始时间不能为空",
            success=False,
            code=ResponseCode.BadRequest
        )
    if project_info.status == 2 and not project_info.end_date:
        return ResponseModel(
            message="项目状态为已完成时，结束时间不能为空",
            success=False,
            code=ResponseCode.BadRequest
        )

    sql = "INSERT INTO project(name,user_id,status,start_date,end_date,role,bg_req,outcome,review,plan) VALUES(?,?,?,?,?,?,?,?,?,?)"
    params = (
        project_info.name,
        request.state.user["id"],
        project_info.status,
        project_info.start_date,
        project_info.end_date,
        project_info.role,
        project_info.bg_req,
        project_info.outcome,
        project_info.review,
        project_info.plan
    )

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="创建项目成功"
    )


@router.put("", response_model=ResponseModel, response_model_exclude_none=True)
async def update_project(
        request: Request,
        project_info: ProjectUpdate
):
    """
    更新项目信息
    """
    if project_info.status == 1 and not project_info.start_date:
        return ResponseModel(
            message="项目状态为进行中时，开始时间不能为空",
            success=False,
            code=ResponseCode.BadRequest
        )
    if project_info.status == 2 and not project_info.end_date:
        return ResponseModel(
            message="项目状态为已完成时，结束时间不能为空",
            success=False,
            code=ResponseCode.BadRequest
        )

    sql = ("UPDATE project SET name=?,status=?,start_date=?,end_date=?,role=?,bg_req=?,outcome=?,review=?,plan=? "
           "WHERE id=? AND user_id=?")
    params = (
        project_info.name,
        project_info.status,
        project_info.start_date,
        project_info.end_date,
        project_info.role,
        project_info.bg_req,
        project_info.outcome,
        project_info.review,
        project_info.plan,
        project_info.id,
        request.state.user["id"],
    )

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="更新项目信息成功"
    )


@router.delete("", response_model=ResponseModel, response_model_exclude_none=True)
async def update_project_delete(
        request: Request,
        project_info: ProjectDelete
):
    """
    删除项目
    """
    sql = "UPDATE project SET deleted=1 WHERE id=? AND user_id=?"
    params = (project_info.id, request.state.user["id"])

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="删除项目成功"
    )