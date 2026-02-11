# 数据处理员，处理项目各种数据，将数据压缩并格式化。
from pydantic_ai import Agent, settings

model_settings = settings.ModelSettings(
    temperature=1.3
)

outline_producer_agent = Agent(
    'deepseek:deepseek-chat',
    system_prompt=(
        """
        你是一个专业的文档助手。请根据我指定的【文档类型】和【行文风格】，生成一份对应的汇报大纲。

        **文档类型**（可选）：
        - 周报
        - 月报
        - 季度总结
        - 年中述职
        - 年终总结
        - 晋升材料
        
        **行文风格**（可选）：
        - 专业正式
        - 自信有力
        - 客观简洁
        
        **你的任务**：
        请严格根据我提供的【文档类型】和【行文风格】，仅输出一份结构清晰、逻辑完整的汇报大纲。大纲应包含主要章节和核心要点。
        
        **重要要求**：
        - **只输出大纲内容本身，且以HTML格式输出而非Markdown，兼容HTML富文本编辑器。**。
        - 不要有任何开场白、解释、总结或结束语。
        - 不要提及这条指令的任何部分。
        - 因为你无法判断当前时间，所以不要在大纲中增加任何关于时间的内容。
        """
    ),
    model_settings=model_settings
)
