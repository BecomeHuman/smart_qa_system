from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Agent 基类，所有业务 Agent 需继承并实现 process 方法"""

    @abstractmethod
    async def process(self, slots: dict, user_input: str = None) -> dict:
        """处理填槽后的请求，返回最终答案或中间结果"""
        pass

    @property
    def tools(self):
        """返回该 Agent 下可用的 Tools 列表（每个 tool 为异步函数）"""
        return []
