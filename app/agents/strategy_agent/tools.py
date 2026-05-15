async def get_activity_templates(activity_type: str) -> list:
    """获取活动模板列表"""
    templates = {
        "扫码活动": [
            {"name": "扫码红包", "roi": 3.5, "participation_rate": "25%"},
            {"name": "扫码积分", "roi": 2.8, "participation_rate": "18%"},
            {"name": "扫码抽奖", "roi": 4.2, "participation_rate": "30%"},
        ],
        "促销活动": [
            {"name": "满减优惠", "roi": 2.0, "participation_rate": "40%"},
            {"name": "买赠活动", "roi": 1.8, "participation_rate": "35%"},
        ],
    }
    return templates.get(activity_type, [])


async def evaluate_roi(activity_name: str, budget: float) -> dict:
    """评估活动 ROI"""
    return {
        "activity": activity_name,
        "budget": budget,
        "estimated_revenue": budget * 3.5,
        "roi": 3.5,
        "break_even_days": 15,
    }
