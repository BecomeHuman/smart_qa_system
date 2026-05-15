from enum import Enum


class ReplyMode(str, Enum):
    LLM_FREE = "llm_free"
    FIXED_UTTERANCE = "fixed_utterance"


class ReplyStrategy:
    def __init__(self, mode: ReplyMode = ReplyMode.LLM_FREE):
        self.mode = mode

    def set_mode(self, mode: ReplyMode):
        self.mode = mode


# 全局实例（可在前端配置接口中动态切换）
reply_strategy = ReplyStrategy()
