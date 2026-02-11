import asyncio
import webbrowser
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request, APIRouter
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, RedirectResponse

from api.project import router as project_router
from api.action import router as action_router
from api.user import router as user_router
from api.dashboard import router as dashboard_router
from api.report import router as report_router
from api.assistant import router as assistant_router
from middleware import jwt_middleware
from schemas.response import ResponseCode, ResponseModel
from utils.logger import logger


# 应用生命周期管理
@asynccontextmanager
async def lifespan(fast_api_app: FastAPI):
    # 创建异步任务延迟打开浏览器
    async def open_browser_delayed():
        """延迟打开浏览器，确保服务器完全启动"""
        # 尝试打开默认浏览器
        url = "http://127.0.0.1:5462"
        try:
            # 等待2秒，确保服务器完全启动
            await asyncio.sleep(1)

            success = webbrowser.open(url)

            if success:
                logger.info(f"浏览器已打开，访问地址: {url}")
            else:
                logger.warning(f"浏览器打开失败，请手动访问: {url}")

        except Exception as e:
            logger.warning(f"打开浏览器时出现异常: {e}")
            logger.warning(f"浏览器打开失败，请手动访问: {url}")

        finally:
            logger.info("按 Command/Curl + C 退出应用。")

    # 启动后台任务打开浏览器
    browser_task = asyncio.create_task(open_browser_delayed())

    yield  # 应用运行期间

    # 关闭时执行
    logger.info("应用退出中...")

    # 如果浏览器任务还在运行，取消它
    if not browser_task.done():
        browser_task.cancel()
        try:
            await browser_task
        except asyncio.CancelledError:
            pass

    # 在这里可以清理资源
    logger.info("应用已退出。")


# 创建FastAPI应用
app = FastAPI(
    title="AI汇报",
    description="通过自然语言及相关资料，生成对应的汇报材料，并实时修改相关内容。",
    version="0.1.0",
    lifespan=lifespan
)

# 挂载静态文件（CSS, JS, 图片等）
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")
app.mount("/assets", StaticFiles(directory="static/assets"), name="assets")


# 主页路由 - 返回HTML文件
@app.get("/")
async def root():
    return RedirectResponse(url="/login.html")

# 动态处理所有HTML文件请求
@app.get("/{filename}.html")
async def serve_html(filename: str):
    html_path = static_dir / f"{filename}.html"
    if html_path.exists():
        return FileResponse(html_path)
    return RedirectResponse(url="/login.html")

@app.get("/{filename}.ico")
async def serve_ico(filename: str):
    html_path = static_dir / f"{filename}.ico"
    if html_path.exists():
        return FileResponse(html_path)
    return JSONResponse(content={"message": "File not found"}, status_code=404)


# 添加中间件
app.middleware("http")(jwt_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法
    allow_headers=["*"],  # 允许所有头
)

# 导入路由
# 创建主 API 路由器
api_router = APIRouter(prefix="/api")
api_router.include_router(project_router, prefix="/project", tags=["项目管理"])
api_router.include_router(action_router, prefix="/action", tags=["行动管理"])
api_router.include_router(user_router, prefix="/user", tags=["用户管理"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["仪表盘"])
api_router.include_router(report_router, prefix="/report", tags=["报告管理"])
api_router.include_router(assistant_router, prefix="/assistant", tags=["AI助手"])
app.include_router(api_router)


# 全局异常处理
# 处理 Pydantic 验证错误
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # 提取第一个错误信息
    first_error = exc.errors()[0]
    error_field = first_error["loc"][-1] if first_error["loc"] else "unknown"
    error_type = first_error["type"]
    ctx = first_error.get("ctx", {})

    # 自定义错误消息映射
    error_messages = {
        "string_too_short": f"{error_field} 长度不能少于 {ctx.get('min_length', '?')} 个字符",
        "string_too_long": f"{error_field} 长度不能超过 {ctx.get('max_length', '?')} 个字符",
        "missing": f"{error_field} 是必填字段",
        "value_error": f"{error_field} 值错误",
        "type_error": f"{error_field} 类型错误",
        "greater_than": f"{error_field} 必须大于 {ctx.get('gt', '?')}",
        "greater_than_equal": f"{error_field} 必须大于等于 {ctx.get('ge', '?')}",
        "less_than": f"{error_field} 必须小于 {ctx.get('lt', '?')}",
        "less_than_equal": f"{error_field} 必须小于等于 {ctx.get('le', '?')}",
    }

    message = error_messages.get(error_type, f"参数验证失败: {first_error['msg']}")

    response = ResponseModel(
        success=False,
        code=ResponseCode.BadRequest,
        message=message,
    )
    return JSONResponse(content=response.model_dump(), status_code=200)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"发生异常: {exc}，request：{request}。")
    response = ResponseModel(
        success=False,
        code=ResponseCode.InternalServerError,
        message="服务器内部出错",
    )
    return JSONResponse(response.model_dump(), status_code=200)


# 基础健康检查端点
@app.get("/health")
async def health_check():
    logger.info("Health check requested")
    return ResponseModel(
        message="OK",
    )


if __name__ == "__main__":
    # 启动uvicorn服务器
    logger.info("开启Uvicorn服务...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=5462,
    )
