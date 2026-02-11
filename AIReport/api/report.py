from datetime import datetime
from typing import List

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

from agent.outline_producer import outline_producer_agent
from agent.text_optimizer import text_optimize_agent
from agent.workflow import GenerateReportWorkFlow
from schemas.report_request import ReportOutlineGenerate, ReportGenerate, ReportUpdate
from schemas.response import ResponseModel, ResponseCode
from utils.db_helper import DBHelper
from utils.html2word import HtmlToWordConverter

router = APIRouter()


@router.get("/type", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_report_type():
    """
    获取报告类型
    """

    sql = "SELECT id,name FROM report_type"

    data = await DBHelper.execute(sql)

    return ResponseModel(
        data=data
    )


@router.get("/style", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_report_style():
    """
    获取报告类型
    """

    sql = "SELECT id,name FROM report_style"

    data = await DBHelper.execute(sql)

    return ResponseModel(
        data=data
    )


@router.get("", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_report_list(
        request: Request,
        name: str = Query("", alias="name"),
        type_id: int = Query(0, alias="typeID"),
):
    """
    获取报告列表
    """

    sql = """
          SELECT a.id, a.name, b.name as type, a.start_date, a.end_date
          FROM report a
                   inner join report_type b
                              ON a.report_type_id = b.id
          WHERE user_id = ?
          """

    params = [request.state.user["id"]]
    if name:
        sql += f" AND name LIKE ?"
        params.append(f"%{name}%")
    if type_id:
        sql += f" AND report_type_id=?"
        params.append(type_id)

    sql += """
           ORDER BY update_time DESC
           """

    data = await DBHelper.execute(sql, tuple(params))

    return ResponseModel(
        data=data
    )


@router.post("/outline_generate", response_model=ResponseModel, response_model_exclude_none=True)
async def generate_report_outline(
        request: Request,
        report_outline_info: ReportOutlineGenerate
):
    """
    创建报告并生成大纲
    """

    # 查询项目信息
    project_sql = """
                  SELECT name, role, bg_req, outcome, review, plan
                  FROM project
                  WHERE deleted = 0
                    AND user_id = ?
                    AND start_date <= ?
                    AND end_date >= ?
                  """

    project_params = (
        request.state.user["id"],
        report_outline_info.end_date,
        report_outline_info.start_date,
    )
    project_info = await DBHelper.execute(project_sql, project_params)

    if not project_info:
        return ResponseModel(
            message="没有检索到任何项目信息",
            success=False,
            code=ResponseCode.InternalServerError
        )

    style_name = "专业正式"
    if report_outline_info.style_id:
        style_sql = "SELECT name FROM report_style where id=?"
        style_data = await DBHelper.execute(style_sql, (report_outline_info.style_id,))

        if not style_data:
            return ResponseModel(
                message="报告风格不存在",
                success=False,
                code=ResponseCode.NotFound
            )
        style_name = style_data[0]["name"]

    type_sql = "SELECT name FROM report_type where id=?"
    type_data = await DBHelper.execute(type_sql, (report_outline_info.type_id,))

    if not type_data:
        return ResponseModel(
            message="报告类型不存在",
            success=False,
            code=ResponseCode.NotFound
        )
    type_name = type_data[0]["name"]

    sql = """
          INSERT INTO report(user_id, name, report_type_id, start_date, end_date, report_style_id, update_time)
          VALUES (?, ?, ?, ?, ?, ?, ?)
          """

    params = (
        request.state.user["id"],
        report_outline_info.name,
        report_outline_info.type_id,
        report_outline_info.start_date,
        report_outline_info.end_date,
        report_outline_info.style_id if report_outline_info.style_id else 1,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    insert_report_result = await DBHelper.execute(sql, params)

    if not insert_report_result:
        return ResponseModel(
            message="创建报告失败",
            success=False,
            code=ResponseCode.InternalServerError
        )
    report_id = insert_report_result[0]["last_row_id"]

    project_sql = """
                  INSERT INTO report_key_project(report_id, project_id)
                  VALUES (?, ?)
                  """
    if report_outline_info.project_id:
        for project_id in report_outline_info.project_id:
            await DBHelper.execute(project_sql, (report_id, project_id))

    outline_producer_prompt = f"文档类型为{type_name}，行文风格为{style_name}。"
    outline_producer_result = await outline_producer_agent.run(outline_producer_prompt)
    outline = outline_producer_result.output

    return ResponseModel(
        data={
            "outline": outline,
            "report_id": report_id
        },
        message="创建报告并生成大纲成功"
    )


@router.post("/generate", response_model=ResponseModel, response_model_exclude_none=True)
async def generate_report(
        request: Request,
        report_req_info: ReportGenerate
):
    """
    生成报告
    """

    # 查询报告信息
    report_sql = """
                 SELECT start_date, end_date, report_style.name AS style, report_type.name AS type
                 FROM report
                          INNER JOIN report_style ON report.report_style_id = report_style.id
                          INNER JOIN report_type ON report.report_type_id = report_type.id
                 WHERE report.id = ?
                   AND report.user_id = ?
                 """
    report_params = (
        report_req_info.report_id,
        request.state.user["id"],
    )

    report_info = await DBHelper.execute(report_sql, report_params)
    if not report_info:
        return ResponseModel(
            message="报告不存在",
            success=False,
            code=ResponseCode.NotFound
        )

    report_info = report_info[0]

    # 查询项目信息
    project_sql = """
                  SELECT id, name, role, bg_req, outcome, review, plan
                  FROM project
                  WHERE deleted = 0
                    AND user_id = ?
                    AND start_date <= ?
                    AND end_date >= ?
                  """

    project_params = (
        request.state.user["id"],
        report_info["end_date"],
        report_info["start_date"],
    )
    project_info = await DBHelper.execute(project_sql, project_params)

    format_project_info = {}
    for project in project_info:
        format_project_info[project["id"]] = {
            "name": project["name"],
            "role": project["role"],
            "bg_req": project["bg_req"],
            "outcome": project["outcome"],
            "review": project["review"],
            "plan": project["plan"],
            "action": []
        }

    if not project_info:
        return ResponseModel(
            message="没有检索到任何项目信息",
            success=False,
            code=ResponseCode.InternalServerError
        )

    # 查询关键项目
    key_project_sql = """
                      SELECT project.name
                      FROM report_key_project
                               INNER JOIN project ON report_key_project.project_id = project.id
                      WHERE report_id = ?
                      """
    key_project_info = await DBHelper.execute(key_project_sql, (report_req_info.report_id,))

    # 查询行动信息
    project_ids = [str(x["id"]) for x in project_info]
    project_id_filter = "(" + ",".join(project_ids) + ")"
    action_sql = ("SELECT project_id, name, content FROM action"
                  " WHERE action_time BETWEEN ? AND ? AND project_id IN ") + project_id_filter
    action_info = await DBHelper.execute(action_sql, (report_info["start_date"], report_info["end_date"]))

    for action in action_info:
        format_project_info[action["project_id"]]["action"].append({
            "name": action["name"],
            "content": action["content"]
        })

    # 生成报告
    content = await GenerateReportWorkFlow.run(
        list(format_project_info.values()), key_project_info, report_req_info.outline, report_info["style"]
    )

    # 保存生成内容
    sql = """
          UPDATE report
          SET content = ?
          WHERE id = ?
          """

    params = (
        content,
        report_req_info.report_id
    )
    await DBHelper.execute(sql, params)

    return ResponseModel(
        data={
            "content": content
        },
        message="报告生成成功"
    )


@router.get("/optimize", response_model=ResponseModel, response_model_exclude_none=True)
async def optimize_text(
        text: str = Query(..., description="待优化文本", min_length=5, alias="text")
):
    """
    优化文本
    """
    text_optimize_agent_result = await text_optimize_agent.run(text)

    return ResponseModel(
        data={
            "text": text_optimize_agent_result.output,
        },
        message="优化成功"
    )


@router.get("/export/{report_id}", response_model=ResponseModel, response_model_exclude_none=True)
async def export_report(
        request: Request,
        report_id: int
):
    """
    导出报告
    """

    # 查询报告信息
    report_sql = """
                 SELECT content
                 FROM report
                 WHERE report.id = ?
                   AND report.user_id = ?
                 """
    report_params = (
        report_id,
        request.state.user["id"],
    )

    report_info = await DBHelper.execute(report_sql, report_params)
    if not report_info:
        return ResponseModel(
            message="报告不存在",
            success=False,
            code=ResponseCode.NotFound
        )

    report_info = report_info[0]

    # 生成报告
    # if export.export_type == "word":
    # 转换为Word文档字节流
    doc_bytes = HtmlToWordConverter.convert_to_bytes(report_info["content"])

    # 创建一个生成器函数来逐块返回数据
    def iter_file():
        yield doc_bytes

    return StreamingResponse(
        iter_file(),
        media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        headers={'Content-Disposition': 'attachment; filename="report.docx"'}
    )
    # else:
    #     return ResponseModel(
    #         message="导出成功"
    #     )


@router.get("/{report_id}", response_model=ResponseModel, response_model_exclude_none=True)
async def view_report(
        request: Request,
        report_id: int,
):
    """
    查看报告
    """

    # 查询报告信息
    report_sql = """
                 SELECT content
                 FROM report
                 WHERE report.id = ?
                   AND report.user_id = ?
                 """
    report_params = (
        report_id,
        request.state.user["id"],
    )

    report_info = await DBHelper.execute(report_sql, report_params)
    if not report_info:
        return ResponseModel(
            message="报告不存在",
            success=False,
            code=ResponseCode.NotFound
        )

    report_info = report_info[0]

    return ResponseModel(
        data={
            "content": report_info["content"]
        },
        message="查看报告成功"
    )


@router.put("", response_model=ResponseModel, response_model_exclude_none=True)
async def update_report(
        request: Request,
        report_info: ReportUpdate,
):
    """
    修改报告
    """

    # 查询报告信息
    report_sql = """
                 SELECT id
                 FROM report
                 WHERE report.id = ?
                   AND report.user_id = ?
                 """
    report_params = (
        report_info.report_id,
        request.state.user["id"],
    )

    report_data = await DBHelper.execute(report_sql, report_params)
    if not report_data:
        return ResponseModel(
            message="报告不存在",
            success=False,
            code=ResponseCode.NotFound
        )

    update_sql = """
                 UPDATE report
                 SET content = ?
                 WHERE id = ?
                 """
    await DBHelper.execute(update_sql, (report_info.content, report_info.report_id))

    return ResponseModel(
        message="修改报告成功"
    )
