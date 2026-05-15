from app.agents.base_agent import BaseAgent


class StrategyAgent(BaseAgent):
    """活动策略 Agent — 处理营销活动建议类请求"""

    async def process(self, slots: dict, user_input: str = None) -> dict:
        return {
            "answer": (
                f"活动策略建议：\n"
                f"活动类型：{slots.get('activity_type', '扫码活动')}\n"
                f"目标人群：{slots.get('target_group', '全量用户')}\n"
                f"推荐方案："
                f"采用「{slots.get('activity_mechanism', '扫码红包')}」机制，"
                f"预估参与率提升 20%，ROI 约 3.5。"
            )
        }

    @property
    def tools(self):
        from app.agents.strategy_agent.tools import get_activity_templates, evaluate_roi
        return [get_activity_templates, evaluate_roi]
