#!/bin/bash
# 用法: bash add_agent.sh <agent_name>
set -e

AGENT_NAME=$1
if [ -z "$AGENT_NAME" ]; then
    echo "用法: bash add_agent.sh <agent_name>"
    echo "示例: bash add_agent.sh fraud"
    exit 1
fi

AGENT_DIR="app/agents/${AGENT_NAME}_agent"
mkdir -p "$AGENT_DIR"

# 生成 __init__.py
cat > "$AGENT_DIR/__init__.py" << PYEOF
from app.agents.base_agent import BaseAgent


class ${AGENT_NAME^}Agent(BaseAgent):
    """${AGENT_NAME} Agent"""

    async def process(self, slots: dict, user_input: str = None) -> dict:
        return {"answer": "新 Agent「${AGENT_NAME}」处理结果"}

    @property
    def tools(self):
        from app.agents.${AGENT_NAME}_agent.tools import example_tool
        return [example_tool]
PYEOF

# 生成 tools.py
cat > "$AGENT_DIR/tools.py" << TOOLEOF

async def example_tool(param: str) -> dict:
    """示例工具函数 — 替换为实际逻辑"""
    return {"result": f"处理参数: {param}"}
TOOLEOF

echo ""
echo "✅ Agent「${AGENT_NAME}」已创建在 $AGENT_DIR"
echo "👉 下一步：在 app/core/agent_manager.py 中注册："
echo ""
echo "    from app.agents.${AGENT_NAME}_agent import ${AGENT_NAME^}Agent"
echo "    agent_manager.register_agent(\"业务_${AGENT_NAME}\", ${AGENT_NAME^}Agent())"
