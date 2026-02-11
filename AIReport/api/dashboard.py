from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Query, Request

from schemas.response import ResponseModel
from utils.db_helper import DBHelper

router = APIRouter()


@router.get("/ratio", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_project_ratio(
        request: Request,
):
    """
    获取项目概览
    """

    sql = "SELECT COUNT(*) as count,status FROM project WHERE user_id = ? AND deleted=0 GROUP BY status"
    params = (request.state.user["id"],)

    data = await DBHelper.execute(sql, params)

    return ResponseModel(
        data=data
    )


@router.get("/time_consuming", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_project_day(
        request: Request,
):
    """
    获取项目耗时
    """

    sql = """SELECT name, start_date
             FROM project
             WHERE start_date IS NOT NULL
               AND user_id = ?
               AND deleted = 0
             ORDER BY start_date ASC LIMIT 5"""
    params = (request.state.user["id"],)

    data = await DBHelper.execute(sql, params)
    result = []
    for item in data:
        # 字符串转时间
        item["start_date"] = datetime.strptime(item["start_date"], "%Y-%m-%d")

        result.append({
            "name": item["name"],
            # 计算天数
            "day": (datetime.now() - item["start_date"]).days,
        })

    return ResponseModel(
        data=result
    )


@router.get("/list", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_project_list(
        request: Request,
):
    """
    获取项目列表
    """

    sql = """SELECT id, name, start_date \
             FROM project
             WHERE start_date IS NOT NULL \
               AND user_id = ? \
               AND deleted = 0 \
               AND status = 1 \
             order by start_date asc"""
    params = (request.state.user["id"],)

    data = await DBHelper.execute(sql, params)
    result = []
    for item in data:
        # 字符串转时间
        item["start_date"] = datetime.strptime(item["start_date"], "%Y-%m-%d")

        result.append({
            "id": item["id"],
            "name": item["name"],
            # 计算天数
            "day": (datetime.now() - item["start_date"]).days,
        })

    return ResponseModel(
        data=result
    )


@router.get("/outcome", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_project_list(
        request: Request,
):
    """
    获取项目列表
    """

    # 获取一个月前的时间
    start_time = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    sql = "SELECT name,outcome,end_date FROM project WHERE user_id = ? AND deleted=0 AND status = 2 AND end_date >= ?"

    params = (request.state.user["id"], start_time)

    sql += " ORDER BY end_date DESC"

    data = await DBHelper.execute(sql, tuple(params))

    return ResponseModel(
        data=data
    )


@router.get("/insights", response_model=ResponseModel[List], response_model_exclude_none=True)
async def ai_insights(
        request: Request,
):
    """
    AI洞察
    1. 已完成项目无成果
    2. 进行中持续超过60天的项目
    3. 进行中项目超过3天没有行动
    """

    result = []
    # 1. 已完成项目未复盘/无成果
    sql_1 = """SELECT name
               FROM project
               WHERE user_id = ?
                 AND deleted = 0
                 AND status = 2
                 AND outcome IS NULL
               ORDER BY start_date ASC"""
    params_1 = (request.state.user["id"],)
    data_1 = await DBHelper.execute(sql_1, params_1)
    if data_1:
        project_name_str = "、".join([item["name"] for item in data_1])
        result.append({
            "content": f"{request.state.user["nickname"]}，<b>{project_name_str}</b>项目已完成但无成果，建议补充一下项目成果呦~"
        })

    # 2. 进行中持续超过60天的项目
    sql_2 = """SELECT name
               FROM project
               WHERE start_date IS NOT NULL
                 AND user_id = ?
                 AND deleted = 0
                 AND status = 1
                 AND start_date < ?
               ORDER BY start_date ASC"""
    params_2 = (request.state.user["id"], (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d"))
    data_2 = await DBHelper.execute(sql_2, params_2)
    if data_2:
        project_name_str = "、".join([item["name"] for item in data_2])
        result.append({
            "content": f"{request.state.user["nickname"]}，<b>{project_name_str}</b>持续“进行中”超过60天了，是否需要更新一下进展或调整计划？"
        })

    # 3. 进行中项目超过3天没有行动
    sql_3 = """SELECT DISTINCT p.name
               FROM project p
                        LEFT JOIN action a ON p.id = a.project_id
                   AND a.action_time >= ?
               WHERE a.id IS NULL
                 AND p.status = 1
                 AND p.user_id = ?
                 AND p.deleted = 0
            """
    params_3 = ((datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d"), request.state.user["id"])
    data_3 = await DBHelper.execute(sql_3, params_3)
    if data_3:
        project_name_str = "、".join([item["name"] for item in data_3])
        result.append({
            "content": f"{request.state.user["nickname"]}，<b>{project_name_str}</b>项目进行中，但近3天没有行动，是否需要更新一下近期行动？"
        })

    return ResponseModel(
        data=result
    )
