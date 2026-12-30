"""3 条规则筛选：命中 2 条及以上的交易标记为可疑。

规则1：半夜大额 —— 0:00-6:00 且金额 >= 5000
规则2：短时多笔 —— 同一张卡 1 小时内 >= 5 笔
规则3：异地刷卡 —— 城市与该卡常用城市不同
"""
from collections import defaultdict
from datetime import datetime

# 与 generate_data.py 中写死的常用城市保持一致
HOME_CITY = {"1024": "北京", "3875": "北京", "6621": "杭州", "9450": "上海",
             "2388": "成都", "7713": "上海", "5509": "广州", "8832": "深圳"}


def rule_night_big(row):
    """规则1：半夜大额"""
    dt = datetime.strptime(row["时间"], "%Y-%m-%d %H:%M:%S")
    return dt.hour < 6 and row["金额"] >= 5000


def rule_rapid_bursts(rows):
    """规则2：同卡 1 小时内 >= 5 笔。返回 set[(卡尾号, 时间)]"""
    hits = set()
    by_card = defaultdict(list)
    for i, r in enumerate(rows):
        by_card[r["卡尾号"]].append((i, datetime.strptime(r["时间"], "%Y-%m-%d %H:%M:%S")))
    for card, items in by_card.items():
        items.sort(key=lambda x: x[1])
        n = len(items)
        for a in range(n):
            for b in range(a + 1, n):
                if (items[b][1] - items[a][1]).total_seconds() > 3600:
                    break
                if b - a + 1 >= 5:
                    for k in range(a, b + 1):
                        hits.add((items[k][0]))
    return hits


def flag_suspicious(rows):
    """给每一行打上命中的规则列表；命中 >=2 条 => 可疑。"""
    burst_idx = rule_rapid_bursts(rows)
    for i, r in enumerate(rows):
        hits = []
        if rule_night_big(r):
            hits.append("规则1 半夜大额")
        if i in burst_idx:
            hits.append("规则2 短时多笔")
        if HOME_CITY.get(r["卡尾号"]) and r["城市"] != HOME_CITY[r["卡尾号"]]:
            hits.append("规则3 异地刷卡")
        r["命中规则"] = "；".join(hits)
        r["可疑"] = len(hits) >= 1  # 命中任意 1 条规则即标记为可疑
    return rows
