from pydantic import BaseModel, Field


class UserLogin(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    password: str = Field(..., min_length=6, max_length=20, description="密码")

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    nickname: str = Field(..., min_length=1, max_length=10, description="用户昵称")


class UserUpdate(BaseModel):
    nickname: str = Field(..., min_length=1, max_length=10, description="用户昵称")


class PasswordUpdate(BaseModel):
    old_password: str = Field(..., min_length=6, max_length=20, description="原密码")
    new_password: str = Field(..., min_length=6, max_length=20, description="新密码")


class UserDelete(BaseModel):
    user_id: int = Field(..., description="用户ID", alias="id")
    deleted: int = Field(..., description="删除状态", alias="deleted")


class UserReset(BaseModel):
    user_id: int = Field(..., description="用户ID", alias="id")
