from pathlib import Path
from typing import Dict, List, Optional
import yaml


class SlotFiller:
    def __init__(self):
        self.rules = self._load_rules()
        self.utterances = self._load_utterances()

    def _load_rules(self) -> dict:
        rules_path = Path(__file__).parent.parent / "rules" / "slot_rules.yaml"
        if rules_path.exists():
            with open(rules_path, encoding="utf-8") as f:
                return yaml.safe_load(f)
        return {"slots": []}

    def _load_utterances(self) -> dict:
        utter_path = Path(__file__).parent.parent / "templates" / "utterances.yaml"
        if utter_path.exists():
            with open(utter_path, encoding="utf-8") as f:
                return yaml.safe_load(f)
        return {}

    def check_missing_slots(self, intent: str, current_slots: Dict) -> List[str]:
        """对比模板，返回缺失槽位"""
        slots_config = self.rules.get("slots", [])
        intent_config = next((s for s in slots_config if s["intent"] == intent), None)
        if not intent_config:
            return []
        required = set(intent_config.get("required_slots", []))
        missing = [s for s in required if s not in current_slots or not current_slots[s]]
        return missing

    def get_slot_names(self, intent: str) -> List[str]:
        """获取某意图的所有必需槽位名称"""
        slots_config = self.rules.get("slots", [])
        intent_config = next((s for s in slots_config if s["intent"] == intent), None)
        if not intent_config:
            return []
        return list(intent_config.get("required_slots", []))

    def generate_utterance(self, intent: str, missing_slot: str) -> str:
        """根据缺失槽位生成追问话术"""
        # 优先使用 utterances.yaml 中的追问话术
        if intent in self.utterances and missing_slot in self.utterances[intent]:
            return self.utterances[intent][missing_slot]
        # 其次使用 slot_rules.yaml 中的 missing_prompts
        slots_config = self.rules.get("slots", [])
        intent_config = next((s for s in slots_config if s["intent"] == intent), None)
        if intent_config:
            prompts = intent_config.get("missing_prompts", {})
            if missing_slot in prompts:
                return prompts[missing_slot]
        return f"请提供 {missing_slot} 的信息。"

    def generate_final_reply(self, intent: str, slots: Dict) -> str:
        """根据完整槽位生成最终固定话术回复"""
        utterances = self.utterances.get(intent, {})
        template = utterances.get("_final_reply", "")
        if template:
            return template.format(**slots)
        return f"根据 {'、'.join(f'{k}={v}' for k, v in slots.items())} 的查询结果如下..."
