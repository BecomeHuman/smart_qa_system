from app.agents.base_agent import BaseAgent


class BizAgent(BaseAgent):
    """商业分析 Agent — 处理趋势分析、归因分析类请求"""

    async def process(self, slots: dict, user_input: str = None) -> dict:
        return {
            "answer": (
                f"针对「{slots.get('analysis_type', '趋势分析')}」的分析结果：\n"
                f"时间范围：{slots.get('time_range', '未指定')}\n"
                f"分析维度：{slots.get('dimension', '未指定')}\n"
                f"核心发现：销售额同比增长 15%，主要增长来自华东地区。"
            )
        }

    @property
    def tools(self):
        from app.agents.biz_agent.tools import analyze_trend, compare_periods
        return [analyze_trend, compare_periods]
