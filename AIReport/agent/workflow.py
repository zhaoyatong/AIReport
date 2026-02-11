import json

from agent.data_processor import data_processor_agent
from agent.data_rater import data_rater_agent
from agent.report_producer import report_producer_agent


class GenerateReportWorkFlow:
    """
    生成报告工作流
    """

    @classmethod
    async def data_process(cls, project_data):
        """
        数据处理
        :param project_data:
        :return:
        """
        if isinstance(project_data, dict) or isinstance(project_data, list):
            project_data = json.dumps(project_data, ensure_ascii=False)
        project_data_agent_result = await data_processor_agent.run(project_data)

        return [x.model_dump() for x in project_data_agent_result.output]

    @classmethod
    async def data_rate(cls, process_project_data, key_project):
        """
        数据占比
        :param process_project_data:
        :param key_project:
        :return:
        """
        for project_data in process_project_data:
            project_data["important"] = False

        if key_project:
            for project in key_project:
                for project_data in process_project_data:
                    if project_data["project_name"] == project["name"]:
                        project_data["important"] = True

        if isinstance(process_project_data, dict) or isinstance(process_project_data, list):
            process_project_data = json.dumps(process_project_data, ensure_ascii=False)
        project_reter_agent_result = await data_rater_agent.run(process_project_data)

        return [x.model_dump() for x in project_reter_agent_result.output]

    @classmethod
    async def generate_report(cls, project_data, project_rate, outline, style):
        """
        生成报告
        :param project_data:
        :param project_rate:
        :param outline:
        :param style:
        :return:
        """

        if isinstance(project_data, dict) or isinstance(project_data, list):
            project_data = json.dumps(project_data, ensure_ascii=False)
        if isinstance(project_rate, dict) or isinstance(project_rate, list):
            project_rate = json.dumps(project_rate, ensure_ascii=False)

        user_dict = {
            "项目信息": project_data,
            "项目占比": project_rate,
            "报告大纲": outline,
            "行文风格": style
        }

        project_data_agent_result = await report_producer_agent.run(json.dumps(user_dict, ensure_ascii=False))

        return project_data_agent_result.output

    @classmethod
    async def run(cls, project_data, key_project, outline, style):
        """
        运行工作流
        :param project_data:
        :param outline:
        :param key_project:
        :param style:
        :return:
        """
        # 1. 数据处理
        process_project_data = await cls.data_process(project_data)

        # 2. 数据评分及占比
        project_rate = await cls.data_rate(process_project_data, key_project)

        # 3. 报告生成
        report = await cls.generate_report(process_project_data, project_rate, outline, style)

        return report