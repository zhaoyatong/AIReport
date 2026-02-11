import datetime
import hashlib
from typing import List

from fastapi import APIRouter, Query, Request

from schemas.response import ResponseModel, ResponseCode
from schemas.user_request import UserCreate, UserUpdate, PasswordUpdate, UserDelete, UserReset, UserLogin
from utils.auth import Auth
from utils.db_helper import DBHelper

router = APIRouter()


@router.get("", response_model=ResponseModel[List], response_model_exclude_none=True)
async def get_user_list(
        request: Request,
        page_size: int = Query(20, alias="pageSize"),
        page_num: int = Query(1, alias="pageNum"),
        name: str = Query("", alias="name")
):
    """
    获取用户列表
    """
    if request.state.user["id"] != 1:
        return ResponseModel(
            message="无权限",
            success=False,
            code=ResponseCode.Forbidden
        )

    if page_num < 1:
        page_num = 1
    if page_size < 1:
        page_size = 20

    sql = "SELECT id,username,nickname,deleted,create_time FROM user WHERE 1=1"
    if name:
        sql += f" AND name LIKE ? or nickname LIKE ?"
        params = (f"%{name}%", f"%{name}%")
    else:
        params = ()

    sql += " ORDER BY id DESC"
    sql += f" LIMIT {page_size} OFFSET {(page_num - 1) * page_size}"

    data = await DBHelper.execute(sql, params)

    return ResponseModel(
        data=data
    )


@router.post("", response_model=ResponseModel, response_model_exclude_none=True)
async def create_user(
        request: Request,
        user_info: UserCreate
):
    """
    创建用户
    """
    if request.state.user["id"] != 1:
        return ResponseModel(
            message="无权限",
            success=False,
            code=ResponseCode.Forbidden
        )

    password = hashlib.md5("123456".encode()).hexdigest()
    create_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    sql = "INSERT INTO user (username, nickname, password, create_time) VALUES (?, ?, ?, ?)"
    params = (user_info.username, user_info.nickname, password, create_time)

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="创建用户成功"
    )


@router.put("/nickname", response_model=ResponseModel, response_model_exclude_none=True)
async def update_nickname(
        request: Request,
        user_info: UserUpdate
):
    """
    更新用户昵称
    """
    sql = "UPDATE user SET nickname=? WHERE id=?"
    params = (user_info.nickname, request.state.user["id"])

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="更新用户昵称成功"
    )


@router.put("/password", response_model=ResponseModel, response_model_exclude_none=True)
async def update_password(
        request: Request,
        user_info: PasswordUpdate
):
    """
    更新用户密码
    """

    if not await verify_user_by_id(request.state.user["id"], user_info.old_password):
        return ResponseModel(
            message="原密码错误",
            success=False,
            code=ResponseCode.Unauthorized
        )

    sql = "UPDATE user SET password=? WHERE id=?"
    password = hashlib.md5(user_info.new_password.encode()).hexdigest()
    params = (password, request.state.user["id"])

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="更新用户密码成功"
    )


@router.put("", response_model=ResponseModel, response_model_exclude_none=True)
async def update_user_delete(
        request: Request,
        user_info: UserDelete
):
    """
    更新用户状态
    """
    if request.state.user["id"] != 1:
        return ResponseModel(
            message="无权限",
            success=False,
            code=ResponseCode.Forbidden
        )
    sql = "UPDATE user SET deleted=? WHERE id=?"
    params = (user_info.deleted, user_info.user_id)

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="更新用户状态成功"
    )


@router.put("/reset", response_model=ResponseModel, response_model_exclude_none=True)
async def reset_user(
        request: Request,
        user_info: UserReset
):
    """
    重置用户密码
    """
    if request.state.user["id"] != 1:
        return ResponseModel(
            message="无权限",
            success=False,
            code=ResponseCode.Forbidden
        )
    sql = "UPDATE user SET password=? WHERE id=?"
    params = (hashlib.md5("123456".encode()).hexdigest(), user_info.user_id)

    await DBHelper.execute(sql, params)

    return ResponseModel(
        message="重置用户密码成功"
    )


@router.post("/login", response_model=ResponseModel, response_model_exclude_none=True)
async def verify_user(
        user_info: UserLogin
):
    """
    用户登录
    """
    user_info = await verify_user_by_username(user_info.username, user_info.password)
    if user_info:
        auth_data = {
            "username": user_info[0]["username"],
            "nickname": user_info[0]["nickname"],
            "id": user_info[0]["id"]
        }
        jwt = Auth.create_access_token(auth_data)
        return ResponseModel(
            message="登录成功",
            data={
                "token": jwt,
                "nickname": user_info[0]["nickname"],
            }
        )
    else:
        return ResponseModel(
            success=False,
            code=ResponseCode.Unauthorized,
            message="用户名或密码错误"
        )


async def verify_user_by_username(username: str, password: str):
    sql = "SELECT * FROM user WHERE username=? AND password=? AND deleted=0"
    params = (username, hashlib.md5(password.encode()).hexdigest())
    data = await DBHelper.execute(sql, params)
    return data


async def verify_user_by_id(user_id: int, password: str):
    sql = "SELECT * FROM user WHERE id=? AND password=? AND deleted=0"
    params = (user_id, hashlib.md5(password.encode()).hexdigest())
    data = await DBHelper.execute(sql, params)
    return len(data) > 0
