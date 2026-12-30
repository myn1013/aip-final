# 信用卡可疑交易提醒助手

> 人工智能程序设计与实践 · 期末大作业
> 方向：② 交易与反欺诈
> 作者：马艺宁（20251030102，经济学院 · 金融计算机）

## 这是什么

一个网页小应用：把一天的信用卡流水读进来，用 3 条简单规则把可疑的几笔挑出来，再调用 DeepSeek 大模型，给每笔可疑交易写一段"为什么可疑、下一步怎么查"的大白话说明。

一句话：**规则负责"筛"，大模型负责"说"。**

## 长什么样

- ① 列表页：全部流水，可疑的行标红
- ② 详情页：选中一笔可疑交易，上面是交易信息，下面是大模型写的说明

## 3 条规则

| 规则 | 含义 |
|---|---|
| 规则1 半夜大额 | 0:00–6:00 且金额 ≥ 5000 元 |
| 规则2 短时多笔 | 同一张卡 1 小时内 ≥ 5 笔（疑似测卡） |
| 规则3 异地刷卡 | 交易城市 ≠ 该卡常用城市 |

命中任意 1 条即标记为可疑。

## 数据

- 由 `generate_data.py` 用 Python 生成 199 条**假**流水（固定随机种子，可复现）
- 其中故意埋了 10 笔可疑交易
- **不含任何真实客户信息**

## 怎么装、怎么跑

```bash
# 1. 装依赖
pip install -r requirements.txt

# 2. （可选）生成数据；仓库里已带一份 data/transactions.csv，跳过也行
python generate_data.py

# 3. 启动网页应用
streamlit run app.py
# 浏览器会自动打开 http://localhost:8501
```

## 怎么接大模型（可选）

程序在**没有密钥**时也能跑（自动用本地模板生成说明）。想真调 DeepSeek：

1. 复制 `.env.example` 为 `.env`
2. 把你的 DeepSeek API Key 填进去：
   ```
   DEEPSEEK_API_KEY=sk-xxxxxxxx
   ```
3. 重新 `streamlit run app.py`

> 密钥只从环境变量 / `.env` 读取，**仓库里不出现任何密钥字面值**。`.env` 已在 `.gitignore` 里。

## 目录结构

```
card-fraud-assistant/
├── app.py                  # Streamlit 网页应用
├── generate_data.py        # 生成模拟流水
├── requirements.txt
├── .env.example            # 密钥模板（不写真密钥）
├── .gitignore
├── data/
│   └── transactions.csv    # 生成的流水
├── app/
│   ├── rules.py            # 3 条规则
│   └── llm.py             # DeepSeek 调用（含降级）
└── 报告.md                 # 课程要求的报告全文
```

## 学术诚信

本项目由本人独立完成；AI 使用情况已在报告第 5 节如实记录；仓库中不含任何密钥。
