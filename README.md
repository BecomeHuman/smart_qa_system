# {{smart_qa_system}}

基于 DeepSeek + FastAPI 的智能多轮填槽对话系统。

## 功能特性

- **意图识别**：支持闲聊、恶意、业务（智能问数/商业分析/活动策略/风险评估）多级分类
- **多轮填槽**：自动检测缺失槽位，生成追问话术，支持上下文槽位累积
- **上下文记忆**：对话历史 + 填槽状态跨轮次保留
- **回复策略**：全局切换「大模型自由发挥」或「固定话术模板」
- **可插拔模板**：提示词、填槽规则、话术模板通过文件热加载，无需重启
- **Agent 扩展**：继承 BaseAgent 快速新增业务 Agent，支持自定义 Tools
- **商业化测试前端**：可视化多轮对话测试、在线配置大模型和话术
- **权限控制**：HTTP Basic Auth 保护管理后台（默认 admin/admin）

## 快速开始

### 1. 环境配置

```bash
cp .env.example .env
```

编辑 `.env`，填入必要配置：

```env
LLM_API_KEY=sk-xxxx
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动服务

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问测试前端

打开浏览器访问：**http://localhost:8000/test**

登录账号：`admin` / `admin`

## 可插拔能力说明

### 🏷️ 提示词模板（app/prompts/）

- 存放位置：`app/prompts/*.txt`
- 新增任意 `.txt` 文件，在意图分类器中动态加载
- 通过测试前端的「意图提示词」面板在线编辑，保存后即时生效

### 📐 填槽规则模板（app/rules/）

- 文件：`app/rules/slot_rules.yaml`
- 定义每个意图的 `required_slots`（必需槽位）和 `missing_prompts`（缺失追问话术）
- 修改 YAML 即可调整填槽逻辑，无需改代码，无需重启

### 💬 固定话术模板（app/templates/）

- 文件：`app/templates/utterances.yaml`
- 定义各意图、各槽位的追问话术和最终回复模板
- 支持 `{slot_name}` 占位符，自动填充实际槽位值

### 🤖 新增 Agent（app/agents/）

1. 运行脚本快速创建：
   ```bash
   bash scripts/add_agent.sh <agent_name>
   ```

2. 或手动创建目录并实现：
   ```python
   # app/agents/my_agent/__init__.py
   from app.agents.base_agent import BaseAgent

   class MyAgent(BaseAgent):
       async def process(self, slots: dict, user_input: str = None) -> dict:
           return {"answer": "自定义处理结果"}

       @property
       def tools(self):
           from app.agents.my_agent.tools import my_tool
           return [my_tool]
   ```

3. 在 `app/core/agent_manager.py` 中注册新的 intent → Agent 映射。

### 🔧 新增 Tools（Agent 级别）

在 Agent 目录下的 `tools.py` 中定义异步函数：

```python
async def my_tool(param: str) -> dict:
    """工具描述（会暴露给大模型）"""
    return {"result": "..."}
```

在 Agent 的 `__init__.py` 中通过 `@property tools` 返回即可。

## 前端接口规范

### POST /v1/chat — 核心对话

请求：
```json
{
  "session_id": "uuid-optional",
  "message": "帮我查一下华东区上个月销售额",
  "current_slots": {}
}
```

响应：
```json
{
  "session_id": "abc-123",
  "intent": "业务_智能问数",
  "reply": "请问要查询哪个指标？",
  "updated_slots": {"time_range": "上个月", "dimension": "华东区"},
  "missing_slots": ["metric"],
  "is_finished": false
}
```

- `session_id`：会话标识，首次为空时自动生成，后续请求传入以保持上下文
- `updated_slots`：当前累积的所有槽位值
- `missing_slots`：尚未填充的槽位列表
- `is_finished`：true 表示槽位已填满，reply 为最终结果

### GET /v1/history/{session_id} — 对话历史

### POST /admin/config — 动态配置（需认证）

```json
{
  "api_key": "sk-xxx",
  "model": "deepseek-chat",
  "reply_mode": "llm_free"
}
```

### GET/POST /admin/prompts/intent — 意图提示词管理

### GET/POST /admin/utterances — 话术模板管理

## 目录结构

```
├── README.md
├── .env.example
├── requirements.txt
├── test_cases.md
├── frontend/
│   └── test_dashboard.html      # 商业化测试前端
├── app/
│   ├── main.py                  # FastAPI 入口 + 路由
│   ├── config.py                # 全局配置
│   ├── middleware/
│   │   └── auth.py              # 权限认证中间件
│   ├── core/
│   │   ├── intent_classifier.py # 意图分类器
│   │   ├── slot_filler.py       # 填槽规则引擎
│   │   ├── memory.py            # 上下文记忆管理
│   │   ├── reply_strategy.py    # 回复策略切换
│   │   ├── llm_config.py        # 大模型配置
│   │   └── agent_manager.py     # Agent 管理器
│   ├── agents/
│   │   ├── base_agent.py        # Agent 基类
│   │   ├── qa_agent/            # 智能问数 Agent
│   │   ├── biz_agent/           # 商业分析 Agent
│   │   ├── strategy_agent/      # 活动策略 Agent
│   │   └── risk_agent/          # 风险评估 Agent
│   ├── prompts/                 # 提示词模板文件夹
│   ├── rules/                   # 填槽规则模板文件夹
│   └── templates/               # 固定话术模板文件夹
└── scripts/
    └── add_agent.sh             # 快速新增 Agent 脚本
```
