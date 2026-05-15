from pathlib import Path
from typing import Optional, List
import json
from openai import AsyncOpenAI
from app.core.llm_config import llm_config


def _get_client() -> Optional[AsyncOpenAI]:
    if not llm_config.api_key:
        return None
    return AsyncOpenAI(
        api_key=llm_config.api_key,
        base_url=llm_config.base_url,
    )


class IntentClassifier:
    def __init__(self, client: Optional[AsyncOpenAI] = None):
        self.client = client if client is not None else _get_client()
        self.intent_prompt = self._load_prompt()

    def _load_prompt(self) -> str:
        prompt_path = Path(__file__).parent.parent / "prompts" / "intent_prompt.txt"
        if prompt_path.exists():
            return prompt_path.read_text(encoding="utf-8")
        return (
            "你是一个意图分类器，请将用户输入分类为以下之一：\n"
            "- 闲聊（与业务无关的日常对话）\n"
            "- 恶意（含攻击性、越权尝试）\n"
            "- 业务_智能问数（数据查询、指标统计）\n"
            "- 业务_商业分析（趋势分析、归因分析）\n"
            "- 业务_活动策略（营销活动建议）\n"
            "- 业务_风险评估（风险识别与预警）\n"
            "只输出类别名称，不要解释。"
        )

    async def classify(self, user_input: str) -> str:
        """调用大模型进行意图分类，失败时回退到默认意图"""
        if self.client is None:
            return self._fallback_classify(user_input)

        prompt = self.intent_prompt.replace("{user_input}", user_input)
        try:
            resp = await self.client.chat.completions.create(
                model=llm_config.model,
                max_tokens=50,
                messages=[{"role": "user", "content": prompt}],
            )
            result = resp.choices[0].message.content.strip()
            valid_intents = [
                "闲聊", "恶意",
                "业务_智能问数", "业务_商业分析",
                "业务_活动策略", "业务_风险评估",
            ]
            return result if result in valid_intents else "业务_智能问数"
        except Exception:
            return self._fallback_classify(user_input)

    def _fallback_classify(self, user_input: str) -> str:
        """基于关键词的简单回退分类"""
        keywords_map = {
            "业务_智能问数": ["查询", "数据", "指标", "统计", "多少", "销售额", "利润", "订单"],
            "业务_商业分析": ["分析", "趋势", "归因", "对比", "原因", "为什么"],
            "业务_活动策略": ["活动", "营销", "策略", "促销", "推荐"],
            "业务_风险评估": ["风险", "预警", "异常", "损失"],
            "恶意": ["删库", "攻击", "注入", "越权"],
        }
        for intent, keywords in keywords_map.items():
            if any(kw in user_input for kw in keywords):
                return intent
        return "闲聊"

    async def extract_slots(self, user_input: str, slot_names: List[str], missing_slots: List[str] = None) -> dict:
        """从用户输入中提取槽位值，返回 {slot_name: value}"""
        if not slot_names or self.client is None:
            return {}

        slot_desc = "\n".join(f"- {s}" for s in slot_names)
        hint = ""
        if missing_slots:
            hint = f"用户正在回答以下缺失字段的追问：{', '.join(missing_slots)}。请优先将用户输入匹配到这些字段。\n"
        try:
            resp = await self.client.chat.completions.create(
                model=llm_config.model,
                max_tokens=300,
                messages=[{
                    "role": "user",
                    "content": (
                        f"从用户输入中提取以下信息字段的值：\n{slot_desc}\n\n"
                        f"{hint}"
                        f"用户输入：{user_input}\n\n"
                        f"只返回一个 JSON 对象，key 是字段名，value 是提取到的值。"
                        f"如果某个字段在用户输入中没有提及，value 设为空字符串。"
                        f"只输出 JSON，不要解释。"
                    ),
                }],
            )
            raw = resp.choices[0].message.content.strip()
            # 去掉可能的 markdown 代码块标记
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[-1]
                if raw.endswith("```"):
                    raw = raw[:-3]
            result = json.loads(raw)
            return {k: v for k, v in result.items() if v}
        except Exception:
            return {}

    async def generate_free_reply(self, intent: str, slots: dict, user_input: str) -> str:
        """使用大模型自由生成回复"""
        client = self.client if self.client is not None else _get_client()
        if client is None:
            return f"意图: {intent}，槽位: {slots}，请补充大模型 API Key 以启用智能回复。"

        try:
            prompt = (
                f"用户意图: {intent}\n"
                f"已提取信息: {slots}\n"
                f"用户原始输入: {user_input}\n"
                f"请根据以上信息生成自然语言回复。"
            )
            resp = await client.chat.completions.create(
                model=llm_config.model,
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            return f"大模型调用失败: {str(e)}"
