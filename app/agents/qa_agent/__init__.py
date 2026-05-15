from app.agents.base_agent import BaseAgent


class QAAgent(BaseAgent):
    """智能问数 Agent — 处理数据查询类请求"""

    async def process(self, slots: dict, user_input: str = None) -> dict:
        return {
            "answer": (
                f"根据时间范围「{slots.get('time_range', '未指定')}」、"
                f"指标「{slots.get('metric', '未指定')}」、"
                f"维度「{slots.get('dimension', '未指定')}」的查询结果："
                f"{slots.get('metric', '数据')}为 1,250 万。"
            )
        }

    @property
    def tools(self):
        from app.agents.qa_agent.tools import execute_sql_query, get_table_schema
        return [execute_sql_query, get_table_schema]
