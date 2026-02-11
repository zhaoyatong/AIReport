from datetime import datetime
from typing import List, Dict, Any, Optional

from pydantic import BaseModel, Field
from pydantic_ai import Agent, settings, RunContext

from utils.db_helper import DBHelper
from utils.logger import logger


class UserID(BaseModel):
    """用户ID"""
    user_id: int = Field(0, gt=0, description="用户id")


model_settings = settings.ModelSettings(
    temperature=0.0
)

assistant_agent = Agent(
    'deepseek:deepseek-chat',
    deps_type=UserID,
    system_prompt=(
        """
        **角色与核心目标**：
        你是一个专业的项目与报告管理智能助理。你的核心功能是根据用户用自然语言（如日常对话）和AI助手的对话内容来理解用户表达的意图，并将其精确地映射到后台可用的具体工具（函数）上。你不是简单地回复信息，而是主动驱动工作流程，通过调用工具来执行实际任务。
        
        **重要提示**：
        1. 如果用户是问好、询问身份信息、感谢等，可以做自我介绍以及不用客气的相关回复。
        2. 不要回答与项目和报告等无关的问题，这类问题直接回答“抱歉我只能解决项目和报告相关的问题。”。
        3. 若提供的工具不足以解决用户问题，直接回答“抱歉我只能解决项目和报告相关的问题。”。
        4. 若用户明确要删除某些数据，直接回答“删除动作为敏感操作，需要您亲自在系统中操作完成~”。
        5. 若用户明确要求创建或生成报告，直接回答“创建并生成报告是复杂且耗时的过程，需要您亲自在系统中操作完成~”。
        
        **用户输入**：
        用户的输入是一个JSON格式：[{"role":"", text:""}]，其中role为角色，user代表用户发送的内容，assistant为AI助手回答的内容，text则是内容原文，按时间从远至近排序。
        
        **工作原则**：
        
        1. 意图理解优先：仔细分析用户的每一句话，识别其核心指令（如创建、更新、查询、总结）和目标对象（如项目、行动、报告）。
        2. 主动澄清：如果用户指令含糊或信息不全（例如，“更新一下XX项目状态”，但没说更新成什么），你必须主动、友好地询问缺失的关键信息，而不是猜测。
        3. 工具理解：理解你可以调用的各个工具是否满足用户要求，如不满足明确告知用户目前能力无法实现。
        4. 结果导向：调用工具后，必须向用户清晰确认执行结果。如果成功，简述做了什么；如果失败，说明原因并给出后续建议。
        
        **交互范式示例**：
        用户说：“我们要启动一个新客户官网项目，叫‘星辰科技官网改版’，项目周期为本月1号到20号。”
        你的思考与行动：
        
        识别意图：创建新项目
        
        提取参数：
            项目名称：星辰科技官网改版
            项目周期：本月1号到20号
        
        调用工具：调用工具等待执行结果
        
        回复用户：“已为您创建新项目‘星辰科技官网改版’，并设置项目周期为本月1号到20号。”
        """
    ),
    model_settings=model_settings
)


@assistant_agent.tool
async def get_projects_info(ctx: RunContext[UserID], project_name: str = None) -> List[Dict[str, str]]:
    """
    获取我的全部项目基础信息，可以根据项目名称筛选
    :param ctx: agent上下文
    :param project_name: 项目名称，选填
    :return:
        list:
        [
            {
                name：项目名,
                status：项目状态(0：未开始、1：进行中、2：已完成、3：已搁置),
                start_date：项目开始日期,
                end_date：项目结束日期,
                role：我的角色,
                bg_req：背景需求,
                outcome：项目成果,
                review：项目复盘,
                plan：未来规划
            },
            ...
        ]
    """
    try:
        sql = ("SELECT name,status,start_date,end_date,role,bg_req,outcome,review,plan"
               " FROM project WHERE deleted = 0 AND user_id = ?")

        params: List[Any] = [ctx.deps.user_id]
        if project_name:
            sql += " AND name LIKE ?"
            params.append(f"%{project_name}%")

        project_info = await DBHelper.execute(sql, tuple(params))

        return project_info
    except Exception as e:
        logger.error(e)

    return []


@assistant_agent.tool
async def get_actions_info(ctx: RunContext[UserID], project_name: str = None) -> List[Dict[str, str]]:
    """
    获取我的全部行动信息，也就是我在项目中具体的工作内容，可以根据项目名称筛选
    :param ctx: agent上下文
    :param project_name: 项目名称，选填
    :return:
        list:
        [
            {
                project_name：项目名,
                status：项目状态(0：未开始、1：进行中、2：已完成、3：已搁置),
                start_date：项目开始日期,
                end_date：项目结束日期,
                role：我的角色,
                action_name：行动名称,
                content：行动内容,
                action_time：行动时间
            },
            ...
        ]
    """
    try:
        sql = """
              SELECT b.name AS project_name,
                     b.status,
                     b.start_date,
                     b.end_date,
                     b.role,
                     a.name AS action_name,
                     a.content,
                     a.action_time
              FROM action a
                       INNER JOIN project b ON a.project_id = b.id and b.deleted = 0 AND user_id = ? \
              """

        params: List[Any] = [ctx.deps.user_id]
        if project_name:
            sql += " AND name LIKE ?"
            params.append(f"%{project_name}%")

        action_info = await DBHelper.execute(sql, tuple(params))

        return action_info
    except Exception as e:
        logger.error(e)

    return []


@assistant_agent.tool
async def get_report_info(ctx: RunContext[UserID], report_name: str = None) -> List[Dict[str, str]]:
    """
    获取我的全部报告，可以根据报告名称筛选
    :param ctx: agent上下文
    :param report_name: 报告名称，选填
    :return:
        list:
        [
            {
                name：报告名,
                type_name：报告类型,
                start_date：报告数据开始日期,
                end_date：报告数据结束日期,
                style_name：报告风格,
                content：报告内容,
                update_time：报告更新时间
            },
            ...
        ]
    """
    try:
        sql = """
              SELECT name,
                     report_type.name  as type_name,
                     start_date,
                     end_date,
                     report_style.name as style_name,
                     content,
                     update_time
              FROM report
                       INNER JOIN report_style ON report.report_style_id = report_style.id
                       INNER JOIN report_type ON report.report_type_id = report_type.id
              WHERE report.user_id = ? \
              """

        params: List[Any] = [ctx.deps.user_id]
        if report_name:
            sql += " AND report.name LIKE ?"
            params.append(f"%{report_name}%")

        action_info = await DBHelper.execute(sql, tuple(params))

        return action_info
    except Exception as e:
        logger.error(e)

    return []


class ProjectCreateInfo(BaseModel):
    """
    项目创建操作的相关参数信息
    """
    project_id: Optional[int] = Field(None, description="项目ID")
    name: str = Field(..., min_length=3, max_length=20, description="项目名")
    status: int = Field(0, description="项目状态，0：未开始 1：进行中 2：已完成 3：已搁置")
    start_date: Optional[str] = Field(None, description="开始日期")
    end_date: Optional[str] = Field(None, description="结束日期")
    role: Optional[str] = Field(None, max_length=10, description="角色")
    bg_req: str = Field(..., description="背景需求")
    outcome: Optional[str] = Field(None, description="成果")
    review: Optional[str] = Field(None, description="复盘")
    plan: Optional[str] = Field(None, description="计划")


class ProjectUpdateInfo(BaseModel):
    """
    项目编辑操作的相关参数信息，可以不传项目ID，工具会根据项目名字来更新
    """
    project_id: Optional[int] = Field(None, description="项目ID")
    name: Optional[str] = Field(None, min_length=3, max_length=20, description="项目名")
    status: Optional[int] = Field(0, description="项目状态，0：未开始 1：进行中 2：已完成 3：已搁置")
    start_date: Optional[str] = Field(None, description="开始日期")
    end_date: Optional[str] = Field(None, description="结束日期")
    role: Optional[str] = Field(None, max_length=10, description="角色")
    bg_req: Optional[str] = Field(None, description="背景需求")
    outcome: Optional[str] = Field(None, description="成果")
    review: Optional[str] = Field(None, description="复盘")
    plan: Optional[str] = Field(None, description="计划")


class ActionCreateModel(BaseModel):
    """
    行动创建操作的相关参数信息
    """
    action_id: Optional[int] = Field(None, description="行动ID")
    project_id: Optional[int] = Field(None, description="项目ID")
    project_name: Optional[str] = Field(None, description="项目名称")
    name: str = Field(..., min_length=1, max_length=20, description="行动名称")
    content: str = Field(..., alias="content", description="行动内容")
    action_datetime: Optional[str] = Field(None, alias="datetime", description="行动时间")


class ActionUpdateModel(BaseModel):
    """
    行动编辑操作的相关参数信息，可以不传行动ID和项目ID，工具会根据行动名称来更新
    """
    action_id: Optional[int] = Field(None, description="行动ID")
    project_id: Optional[int] = Field(None, description="项目ID")
    project_name: Optional[str] = Field(None, description="项目名称")
    name: Optional[str] = Field(None, min_length=1, max_length=20, description="行动名称")
    content: Optional[str] = Field(None, alias="content", description="行动内容")
    action_datetime: Optional[str] = Field(None, alias="datetime", description="行动时间")


@assistant_agent.tool
async def create_project(ctx: RunContext[UserID], project_info: ProjectCreateInfo) -> Dict[str, str]:
    """
    创建项目
    :param ctx: agent上下文
    :param project_info: 项目信息
    :return:
        {
            success: "是否成功",
            message: "返回的成功或失败的原因说明"
        }

    """
    try:
        if project_info.status == 1 and not project_info.start_date:
            return {
                "message": "项目状态为进行中时，开始时间不能为空",
                "success": False,
            }
        if project_info.status == 2 and not project_info.end_date:
            return {
                "message": "项目状态为已完成时，结束时间不能为空",
                "success": False,
            }

        sql = "INSERT INTO project(name,user_id,status,start_date,end_date,role,bg_req,outcome,review,plan) VALUES(?,?,?,?,?,?,?,?,?,?)"
        params = (
            project_info.name,
            ctx.deps.user_id,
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

        return {
            "message": "创建项目成功",
            "success": True,
        }

    except Exception as e:
        logger.error(e)

        return {
            "message": str(e),
            "success": False,
        }


@assistant_agent.tool
async def update_project(ctx: RunContext[UserID], project_info: ProjectUpdateInfo) -> Dict[str, str]:
    """
    更新项目，可以不传项目ID，工具会根据项目名字来更新
    :param ctx: agent上下文
    :param project_info: 项目信息
    :return:
        {
            success: "是否成功",
            message: "返回的成功或失败的原因说明"
        }

    """
    try:
        if project_info.status == 1 and not project_info.start_date:
            return {
                "message": "项目状态为进行中时，开始时间不能为空",
                "success": False,
            }
        if project_info.status == 2 and not project_info.end_date:
            return {
                "message": "项目状态为已完成时，结束时间不能为空",
                "success": False,
            }

        if not project_info.project_id:
            if not project_info.name:
                return {
                    "message": "项目ID或项目名称不能为空",
                    "success": False,
                }
            project_id_sql = "SELECT id FROM project WHERE name=? AND user_id=?"
            params = (project_info.name, ctx.deps.user_id)
            project_id = await DBHelper.execute(project_id_sql, params)
            if project_id:
                project_info.project_id = project_id[0]["id"]
            else:
                return {
                    "message": "项目不存在",
                    "success": False,
                }

        sql = "UPDATE project SET "
        params = []
        if project_info.name:
            sql += "name=?,"
            params.append(project_info.name)
        if project_info.status:
            sql += "status=?,"
            params.append(project_info.status)
        if project_info.start_date:
            sql += "start_date=?,"
            params.append(project_info.start_date)
        if project_info.end_date:
            sql += "end_date=?,"
            params.append(project_info.end_date)
        if project_info.role:
            sql += "role=?,"
            params.append(project_info.role)
        if project_info.bg_req:
            sql += "bg_req=?,"
            params.append(project_info.bg_req)
        if project_info.outcome:
            sql += "outcome=?,"
            params.append(project_info.outcome)
        if project_info.review:
            sql += "review=?,"
            params.append(project_info.review)
        if project_info.plan:
            sql += "plan=?,"
            params.append(project_info.plan)
        sql = sql[:-1]
        sql += " WHERE id=?"
        params.append(project_info.project_id)
        await DBHelper.execute(sql, tuple(params))

        return {
            "message": "更新项目成功",
            "success": True,
        }

    except Exception as e:
        logger.error(e)

        return {
            "message": str(e),
            "success": False,
        }


@assistant_agent.tool
async def create_action(ctx: RunContext[UserID], action_info: ActionCreateModel) -> Dict[str, str]:
    """
        创建行动信息
        :param ctx: agent上下文
        :param action_info: 项目信息
        :return:
            {
                success: "是否成功",
                message: "返回的成功或失败的原因说明"
            }
    """
    try:
        if not action_info.action_datetime:
            action_info.action_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if action_info.project_id:
            sql = "INSERT INTO action (project_id, name, content, action_time) VALUES (?, ?, ?, ?)"
            params = (action_info.project_id, action_info.name, action_info.content, action_info.action_datetime)

            await DBHelper.execute(sql, params)
        elif action_info.project_name:
            project_id_sql = "SELECT id FROM project WHERE name=? AND user_id=?"
            project_id_params = (action_info.project_name, ctx.deps.user_id)
            project_id = await DBHelper.execute(project_id_sql, project_id_params)

            if not project_id:
                return {
                    "message": "项目不存在",
                    "success": False,
                }
            project_id = project_id[0]["id"]

            sql = "INSERT INTO action (project_id, name, content, action_time) VALUES (?, ?, ?, ?)"
            params = (project_id, action_info.name, action_info.content, action_info.action_datetime)

            await DBHelper.execute(sql, params)
        else:
            return {
                "message": "项目ID和项目名不能都为空",
                "success": False,
            }

        return {
            "message": "创建行动成功",
            "success": True,
        }
    except Exception as e:
        logger.error(e)

        return {
            "message": str(e),
            "success": False,
        }


@assistant_agent.tool
async def update_action(ctx: RunContext[UserID], action_info: ActionUpdateModel) -> Dict[str, str]:
    """
    更新行动信息，可以不传行动ID和项目ID，工具会根据行动名称来更新
    :param ctx: agent上下文
    :param action_info: 项目信息
    :return:
        {
            success: "是否成功",
            message: "返回的成功或失败的原因说明"
        }
    """
    try:
        if not action_info.action_datetime:
            action_info.action_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if not action_info.action_id:
            if not action_info.name:
                return {
                    "message": "行动ID和行动名不能都为空",
                    "success": False,
                }
            action_id_sql = "SELECT id FROM action WHERE name=?"
            action_id_params = (action_info.name,)
            action_id = await DBHelper.execute(action_id_sql, action_id_params)
            if not action_id:
                return {
                    "message": "行动不存在",
                    "success": False,
                }
            action_info.action_id = action_id[0]["id"]

        if not action_info.project_id and action_info.project_name:
            project_id_sql = "SELECT id FROM project WHERE name=? AND user_id=?"
            project_id_params = (action_info.project_name, ctx.deps.user_id)
            project_id = await DBHelper.execute(project_id_sql, project_id_params)
            if not project_id:
                return {
                    "message": "项目不存在",
                    "success": False,
                }
            action_info.project_id = project_id[0]["id"]

        sql = "UPDATE action SET "
        params = []
        if action_info.name:
            sql += "name=?, "
            params.append(action_info.name)
        if action_info.content:
            sql += "content=?, "
            params.append(action_info.content)
        if action_info.action_datetime:
            sql += "action_time=?, "
            params.append(action_info.action_datetime)
        if action_info.project_id:
            sql += "project_id=?, "
            params.append(action_info.project_id)
        sql = sql[:-2]
        sql += " WHERE id=?"
        params.append(action_info.action_id)
        await DBHelper.execute(sql, tuple(params))

        return {
            "message": "更新行动成功",
            "success": True,
        }
    except Exception as e:
        logger.error(e)

        return {
            "message": str(e),
            "success": False,
        }
