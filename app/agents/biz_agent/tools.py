async def analyze_trend(metric: str, time_range: str, dimension: str = None) -> dict:
    """分析指标趋势"""
    return {
        "metric": metric,
        "time_range": time_range,
        "trend": "上升",
        "growth_rate": "15%",
        "key_factors": ["季节性增长", "促销活动"],
    }


async def compare_periods(metric: str, period_a: str, period_b: str) -> dict:
    """对比两个时间段的指标"""
    return {
        "period_a": period_a,
        "period_b": period_b,
        "change": "+12.5%",
        "conclusion": f"{period_b} 较 {period_a} 增长 12.5%",
    }
