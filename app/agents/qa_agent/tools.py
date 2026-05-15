async def execute_sql_query(query: str) -> dict:
    """执行 SQL 查询并返回结果。实际项目中替换为真实数据库连接。"""
    # TODO: 替换为真实数据库连接（如 SQLAlchemy、psycopg2）
    return {"columns": ["metric", "value"], "rows": [["销售额", 12500000]]}


async def get_table_schema(table_name: str) -> dict:
    """获取数据表结构信息。"""
    # TODO: 替换为真实 schema 查询
    schemas = {
        "orders": {"columns": ["id", "amount", "date", "region", "product_id"]},
        "products": {"columns": ["id", "name", "category", "price"]},
    }
    return schemas.get(table_name, {"error": f"表 {table_name} 不存在"})
