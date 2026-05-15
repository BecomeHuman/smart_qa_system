from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Optional, Dict, List
import uuid

from app.core.intent_classifier import IntentClassifier
from app.core.slot_filler import SlotFiller
from app.core.memory import ConversationMemory, TurnContext
from app.core.reply_strategy import reply_strategy, ReplyMode
from app.core.llm_config import llm_config
from app.middleware.auth import verify_admin

app = FastAPI(title="智能填槽对话系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局实例
intent_classifier = IntentClassifier()
slot_filler = SlotFiller()
memory = ConversationMemory()


# ─── 请求/响应模型 ─────────────────────────────────────────

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    current_slots: Optional[Dict[str, str]] = None


class ChatResponse(BaseModel):
    session_id: str
    intent: str
    reply: str
    updated_slots: Dict[str, str]
    missing_slots: List[str]
    is_finished: bool


class ConfigUpdate(BaseModel):
    api_key: Optional[str] = None
    model: Optional[str] = None
    reply_mode: Optional[str] = None


class PromptContent(BaseModel):
    content: str


class HistoryResponse(BaseModel):
    session_id: str
    turns: List[dict]
    accumulated_slots: Dict[str, str]


# ─── 核心对话接口 ───────────────────────────────────────────

@app.post("/v1/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())
    current_slots = req.current_slots or {}

    # 1. 意图识别
    intent = await intent_classifier.classify(req.message)

    # 2. 填槽中意图粘性：如上轮有缺失槽位，保持上轮意图（用户正在应答追问）
    last_intent = memory.get_last_intent(session_id)
    last_missing = memory.get_last_missing(session_id)
    if last_missing and last_intent and intent != last_intent:
        intent = last_intent

    # 3. 意图切换时清空旧槽位
    if last_intent and intent != last_intent:
        memory.clear_accumulated_slots(session_id)

    # 4. 获取该意图的必需槽位名列表，用 LLM 从用户输入中提取槽位值
    all_slot_names = slot_filler.get_slot_names(intent)
    extracted = await intent_classifier.extract_slots(req.message, all_slot_names, last_missing)

    # 5. 合并已累积的槽位 + LLM 提取的槽位 + 请求传入的槽位
    accumulated = memory.get_accumulated_slots(session_id)
    merged_slots = {**accumulated, **extracted, **current_slots}

    # 6. 填槽检测
    missing = slot_filler.check_missing_slots(intent, merged_slots)
    is_finished = len(missing) == 0

    # 7. 生成回复
    if is_finished:
        if reply_strategy.mode == ReplyMode.LLM_FREE:
            reply = await intent_classifier.generate_free_reply(intent, merged_slots, req.message)
        else:
            reply = slot_filler.generate_final_reply(intent, merged_slots)
    else:
        next_missing = missing[0]
        reply = slot_filler.generate_utterance(intent, next_missing)

    # 8. 记录上下文
    turn = TurnContext(
        user_input=req.message, intent=intent, slots=merged_slots,
        reply=reply, missing_slots=missing,
    )
    memory.add_turn(session_id, turn)

    return ChatResponse(
        session_id=session_id,
        intent=intent,
        reply=reply,
        updated_slots=merged_slots,
        missing_slots=missing,
        is_finished=is_finished,
    )


@app.get("/v1/history/{session_id}", response_model=HistoryResponse)
async def get_history(session_id: str):
    return HistoryResponse(
        session_id=session_id,
        turns=[t.model_dump() for t in memory.get_conversation_context(session_id, last_n=20)],
        accumulated_slots=memory.get_accumulated_slots(session_id),
    )


# ─── 管理后台接口 ───────────────────────────────────────────

@app.post("/admin/config")
async def update_config(update: ConfigUpdate, username: str = Depends(verify_admin)):
    if update.api_key:
        llm_config.api_key = update.api_key
    if update.model:
        llm_config.model = update.model
    if update.reply_mode:
        reply_strategy.set_mode(ReplyMode(update.reply_mode))
    return {"status": "ok", "reply_mode": reply_strategy.mode.value}


@app.get("/admin/config")
async def get_config(username: str = Depends(verify_admin)):
    return {
        "model": llm_config.model,
        "reply_mode": reply_strategy.mode.value,
    }


@app.get("/admin/prompts/intent")
async def get_intent_prompt(username: str = Depends(verify_admin)):
    prompt_path = Path("app/prompts/intent_prompt.txt")
    return {"content": prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else ""}


@app.post("/admin/prompts/intent")
async def update_intent_prompt(data: PromptContent, username: str = Depends(verify_admin)):
    prompt_path = Path("app/prompts/intent_prompt.txt")
    prompt_path.write_text(data.content, encoding="utf-8")
    intent_classifier.intent_prompt = data.content  # 热更新
    return {"status": "ok"}


@app.get("/admin/utterances")
async def get_utterances(username: str = Depends(verify_admin)):
    import yaml
    utter_path = Path("app/templates/utterances.yaml")
    if utter_path.exists():
        with open(utter_path, encoding="utf-8") as f:
            return yaml.safe_load(f)
    return {}


@app.post("/admin/utterances")
async def update_utterances(data: dict, username: str = Depends(verify_admin)):
    import yaml
    utter_path = Path("app/templates/utterances.yaml")
    with open(utter_path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True)
    slot_filler.utterances = slot_filler._load_utterances()  # 热更新
    return {"status": "ok"}


# ─── 根路径重定向 ─────────────────────────────────────────────

@app.get("/")
async def root():
    return RedirectResponse(url="/test")


# ─── 静态文件（测试前端）─────────────────────────────────────

from pathlib import Path

frontend_dir = Path("frontend")
if frontend_dir.exists():
    app.mount("/test", StaticFiles(directory="frontend", html=True), name="test")
