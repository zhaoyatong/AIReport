from fastapi import Request
from starlette.responses import JSONResponse

from schemas.response import ResponseCode
from utils.auth import Auth

# 不需要验证的路由列表
PUBLIC_ROUTES = {
    "/api/user/login",
    "/docs",
    "/openapi.json",
    "/health",
    "/"
}

# 静态文件
STATIC_PREFIXES = {
    '.html', '.js', '.css', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.woff', '.woff2', '.ttf'
}


async def jwt_middleware(request: Request, call_next):
    # 检查是否是公开路由
    if request.url.path in PUBLIC_ROUTES:
        return await call_next(request)

    # 检查静态文件路由（根据前缀）
    if any(request.url.path.endswith(prefix) for prefix in STATIC_PREFIXES):
        return await call_next(request)

    # 获取token
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return JSONResponse(
            status_code=200,
            content={
                "success": False,
                "message": "身份令牌信息错误",
                "status_code": ResponseCode.Unauthorized
            }
        )

    token = auth_header.replace("Bearer ", "")
    payload = Auth.verify_token(token)

    if not payload:
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "message": "身份验证失败",
                "status_code": ResponseCode.Unauthorized
            }
        )

    # 将用户信息存储到request.state中
    request.state.user = payload

    return await call_next(request)
