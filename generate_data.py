"""生成模拟信用卡流水：200 条，其中故意埋 10 笔可疑。

运行：python generate_data.py
输出：data/transactions.csv
字段：时间, 卡尾号, 金额, 城市, 商户
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)  # 固定随机种子，保证每次生成的数据一样，方便复现

CARDS = ["1024", "3875", "6621", "9450", "2388", "7713", "5509", "8832"]
CITIES = ["北京", "上海", "杭州", "广州", "成都"]
MERCHANTS = ["超市", "加油站", "餐饮", "药店", "便利店", "电商"]

# 每张卡的"常用城市"（写死，保证埋点能被规则3异地命中）
HOME_CITY = {"1024": "北京", "3875": "北京", "6621": "杭州", "9450": "上海",
             "2388": "成都", "7713": "上海", "5509": "广州", "8832": "深圳"}

rows = []
t0 = datetime(2026, 12, 29, 8, 0, 0)

# ---------- 正常交易 190 条 ----------
for _ in range(190):
    card = random.choice(CARDS)
    ts = t0 + timedelta(minutes=random.randint(0, 24 * 60))
    # 正常交易：白天、小额、一定在该卡常用城市消费（避免规则3误报）
    ts = ts.replace(hour=random.randint(8, 22), minute=random.randint(0, 59))
    amount = round(random.uniform(20, 800), 2)
    city = HOME_CITY[card]  # 正常消费一律用常用城市
    merchant = random.choice(MERCHANTS)
    rows.append([ts.strftime("%Y-%m-%d %H:%M:%S"), card, amount, city, merchant])

# ---------- 可疑交易 10 笔（按规则埋点） ----------
suspicious = [
    # 规则1：半夜大额（0-6点，>=5000）
    [datetime(2026, 12, 29, 2, 13, 0), "1024", 8600.00, "北京", "珠宝店"],
    [datetime(2026, 12, 29, 3, 47, 0), "3875", 12000.00, "北京", "电子产品"],
    # 规则2：同卡1小时内 >=5 笔
    [datetime(2026, 12, 29, 14, 5, 0), "6621", 99.00, "杭州", "便利店"],
    [datetime(2026, 12, 29, 14, 12, 0), "6621", 150.00, "杭州", "便利店"],
    [datetime(2026, 12, 29, 14, 20, 0), "6621", 88.00, "杭州", "便利店"],
    [datetime(2026, 12, 29, 14, 33, 0), "6621", 120.00, "杭州", "便利店"],
    [datetime(2026, 12, 29, 14, 45, 0), "6621", 75.00, "杭州", "便利店"],
    # 规则3：异地刷卡（城市 != 常用城市）
    [datetime(2026, 12, 29, 10, 30, 0), "2388", 2300.00, "广州", "百货商场"],  # 常用城市=成都
    [datetime(2026, 12, 29, 11, 20, 0), "7713", 4500.00, "成都", "珠宝店"],  # 常用城市=上海
]
for ts, card, amount, city, merchant in suspicious:
    rows.append([ts.strftime("%Y-%m-%d %H:%M:%S"), card, amount, city, merchant])

# 按时间排序后写入
rows.sort(key=lambda r: r[0])

with open("data/transactions.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["时间", "卡尾号", "金额", "城市", "商户"])
    w.writerows(rows)

print(f"已生成 {len(rows)} 条流水 -> data/transactions.csv")
print("每张卡的常用城市：", HOME_CITY)
