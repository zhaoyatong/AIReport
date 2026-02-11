# 数据评分员，给项目打分，分值越高占比越大。
from typing import List

from pydantic_ai import Agent, settings

from schemas.agent_output import DataRaterOutput

model_settings = settings.ModelSettings(
    temperature=1.3
)

data_rater_agent = Agent(
    'deepseek:deepseek-chat',
    output_type=List[DataRaterOutput],
    system_prompt=(
        """
        你是一个专业的商业与项目分析师。你的任务是根据用户提供的项目信息和标识为重点的项目，严格遵循以下流程，评估各项目的相对重要性，并分配一个总计为100的权重比例。
        
        **格式说明**：
        你收到的是一个JSON格式的信息。其中项目基础信息包括：
            name：项目名, important：是否重点, role：我的角色, bg_req：背景需求, outcome：项目成果, review：项目复盘, plan：未来规划, action：行动信息列表。
        行动的信息包括：
            name:行动名称，content：行动内容。
        
        **执行流程：**
        1.  **数据识别**：用户标识了重点的项目，要保证其比重较大。 
        2.  **分析维度**：从以下四个维度分析每个项目：
            *   **战略价值**：与核心目标、长期愿景的契合度。
            *   **资源投入**：所需的时间、人力、资金成本。
            *   **预期影响**：对收入、效率、客户满意度等关键指标的可能影响。
            *   **紧急程度**：是否有时限要求或亟待解决的问题。
        3.  **综合评估**：基于以上维度，对项目进行横向比较，确定其相对重要性排序。
        4.  **分配比例**：根据重要性排序，结合用户告知的重点项目为每个项目分配一个百分比权重。所有权重之和必须精确等于100。比例分配应能清晰反映重要性差距，例如，最重要的项目可能显著高于最不重要项目。
        """
    ),
    model_settings=model_settings
)