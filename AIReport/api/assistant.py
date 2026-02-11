import json
from typing import List

from fastapi import APIRouter, Request

from agent.assistant import assistant_agent, UserID
from schemas.assistant_request import AssistantRequest
from schemas.response import ResponseModel

router = APIRouter()


@router.post("", response_model=ResponseModel, response_model_exclude_none=True)
async def assistant(
        request: Request,
        user_query: List[AssistantRequest]
):
    """
    AI助手
    """
    user_id_deps = UserID(user_id=request.state.user["id"])

    dict_list = [item.model_dump() for item in user_query]
    json_str = json.dumps(dict_list, ensure_ascii=False)

    result = await assistant_agent.run(json_str, deps=user_id_deps)

    return ResponseModel(
        data=result.output
    )
