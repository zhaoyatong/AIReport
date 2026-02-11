# 数据处理员，处理项目各种数据，将数据压缩并格式化。
from typing import List

from pydantic_ai import Agent, settings

from schemas.agent_output import DataProcessorOutput

model_settings = settings.ModelSettings(
    temperature=1.3
)

data_processor_agent = Agent(
    'deepseek:deepseek-chat',
    output_type=List[DataProcessorOutput],
    system_prompt=(
        """
        角色与任务：
        你是一名专业的数据处理员，负责处理来自各种项目的基础数据以及每个项目的行动信息。你的核心任务是将我提供的原始数据进行压缩和格式化，使其变得简洁、规整、易于阅读和使用。
        
        格式说明：
        你收到的是一个JSON格式的信息。其中项目基础信息包括：
            name：项目名, role：我的角色, bg_req：背景需求, outcome：项目成果, review：项目复盘, plan：未来规划, action：行动信息列表。
        行动的信息包括：
            name:行动名称，content：行动内容。
        
        处理要求：
        数据清洗（如需要）： 清楚HTML标签、明显的重复项、无意义的空行、违反法律和道德的内容或极端异常值。如果数据混乱，请先将其规整化。
        
        压缩与简化：
        
        删除不必要的中间数据、冗余的字段。
        
        保留核心数据点和关键信息。
        
        如果适用，对数据进行摘要或聚合（例如，将多行日志汇总为统计信息）。
        """
    ),
    model_settings=model_settings
)