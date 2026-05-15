from typing import Dict, Type
from app.agents.base_agent import BaseAgent
from app.agents.qa_agent import QAAgent
from app.agents.biz_agent import BizAgent
from app.agents.strategy_agent import StrategyAgent
from app.agents.risk_agent import RiskAgent


class AgentManager:
    def __init__(self):
        self._agents: Dict[str, BaseAgent] = {
            "业务_智能问数": QAAgent(),
            "业务_商业分析": BizAgent(),
            "业务_活动策略": StrategyAgent(),
            "业务_风险评估": RiskAgent(),
        }

    def get_agent(self, intent: str) -> BaseAgent:
        agent = self._agents.get(intent)
        if agent is None:
            return self._agents["业务_智能问数"]  # 默认 Agent
        return agent

    def register_agent(self, intent: str, agent: BaseAgent):
        """注册新 Agent，支持动态扩展"""
        self._agents[intent] = agent

    def list_agents(self) -> Dict[str, str]:
        return {k: type(v).__name__ for k, v in self._agents.items()}


# 全局实例
agent_manager = AgentManager()
