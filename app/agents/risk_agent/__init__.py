from app.agents.base_agent import BaseAgent


class RiskAgent(BaseAgent):
    """风险评估 Agent — 处理风险识别与预警类请求"""

    async def process(self, slots: dict, user_input: str = None) -> dict:
        return {
            "answer": (
                f"风险评估结果：\n"
                f"风险类型：{slots.get('risk_type', '综合风险')}\n"
                f"评估对象：{slots.get('target', '全业务')}\n"
                f"风险等级：中等\n"
                f"主要风险点：{slots.get('risk_type', '数据')}相关指标存在异常波动，"
                f"建议持续监控。"
            )
        }

    @property
    def tools(self):
        from app.agents.risk_agent.tools import scan_anomalies, get_risk_report
        return [scan_anomalies, get_risk_report]
