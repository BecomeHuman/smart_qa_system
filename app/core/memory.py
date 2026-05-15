from typing import Dict, List, Optional
from pydantic import BaseModel


class TurnContext(BaseModel):
    user_input: str
    intent: str
    slots: Dict
    reply: str
    missing_slots: List[str] = []


class ConversationMemory:
    """对话上下文记忆 + 填槽上下文记忆"""

    def __init__(self, max_history: int = 10):
        self._history: Dict[str, List[TurnContext]] = {}  # session_id -> turns
        self._slots_memory: Dict[str, Dict] = {}  # session_id -> accumulated slots
        self._last_intent: Dict[str, str] = {}  # session_id -> last intent
        self._last_missing: Dict[str, List[str]] = {}  # session_id -> missing slots from last turn
        self.max_history = max_history

    def add_turn(self, session_id: str, turn: TurnContext):
        """记录一轮对话并更新槽位累积"""
        if session_id not in self._history:
            self._history[session_id] = []
        self._history[session_id].append(turn)
        if len(self._history[session_id]) > self.max_history:
            self._history[session_id].pop(0)

        if session_id not in self._slots_memory:
            self._slots_memory[session_id] = {}
        self._slots_memory[session_id].update(turn.slots)

        self._last_intent[session_id] = turn.intent
        self._last_missing[session_id] = turn.missing_slots

    def get_accumulated_slots(self, session_id: str) -> Dict:
        """获取某个会话已累积的槽位值"""
        return self._slots_memory.get(session_id, {})

    def clear_accumulated_slots(self, session_id: str):
        """清空累积槽位（意图切换时调用）"""
        self._slots_memory.pop(session_id, None)

    def get_last_intent(self, session_id: str) -> Optional[str]:
        """获取上次意图"""
        return self._last_intent.get(session_id)

    def get_last_missing(self, session_id: str) -> List[str]:
        """获取上次缺失槽位"""
        return self._last_missing.get(session_id, [])

    def get_conversation_context(self, session_id: str, last_n: int = 3) -> List[TurnContext]:
        """获取最近 N 轮对话历史"""
        history = self._history.get(session_id, [])
        return history[-last_n:]

    def clear_session(self, session_id: str):
        """清除指定会话"""
        self._history.pop(session_id, None)
        self._slots_memory.pop(session_id, None)
        self._last_intent.pop(session_id, None)
        self._last_missing.pop(session_id, None)
