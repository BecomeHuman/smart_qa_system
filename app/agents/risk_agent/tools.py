async def scan_anomalies(metric: str, threshold: float = 0.1) -> dict:
    """扫描指标异常"""
    return {
        "metric": metric,
        "anomalies": [
            {"date": "2025-05-10", "value": 1250, "deviation": "+15%"},
            {"date": "2025-05-12", "value": 980, "deviation": "-12%"},
        ],
        "severity": "medium",
    }


async def get_risk_report(target: str, risk_type: str) -> dict:
    """获取风险评估报告"""
    return {
        "target": target,
        "risk_type": risk_type,
        "overall_risk": "中等",
        "details": ["数据波动在可接受范围内", "无重大异常"],
        "recommendations": ["建议增加监控频率", "关注华东区数据"],
    }
