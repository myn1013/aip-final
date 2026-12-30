"""调用 DeepSeek 给可疑交易写说明。

密钥只从环境变量 DEEPSEEK_API_KEY 读取，代码里绝不出现密钥字面值。
如果没配密钥（或调用失败），自动降级为本地模板生成说明，保证程序依然能跑。
"""
import os
from pathlib import Path

PROMPT = """你是一名银行反欺诈风控助手。下面是一条被规则标记为可疑的信用卡交易。
请用大白话写两段话，严格依据给出的信息，不要编造：
第一段：为什么可疑（2-3 句话）。
第二段：下一步建议怎么核查（1 句话）。
按如下格式输出：
理由：...
建议：...

交易信息：
时间：{time}
卡尾号：{card}
金额：{amount} 元
城市：{city}
商户：{merchant}
命中规则：{hits}
"""


def explain_with_llm(row):
    """返回 (说明文字, 是否来自大模型)。"""
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    # 也支持从 .env 文件读（不提交到仓库）
    if not key:
        env_file = Path(__file__).parent.parent / ".env"
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8").splitlines():
                if line.startswith("DEEPSEEK_API_KEY="):
                    key = line.split("=", 1)[1].strip()
                    break
    prompt = PROMPT.format(
        time=row["时间"], card=row["卡尾号"], amount=row["金额"],
        city=row["城市"], merchant=row["商户"], hits=row["命中规则"],
    )
    if key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=key, base_url="https://api.deepseek.com")
            resp = client.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=300,
            )
            return resp.choices[0].message.content.strip(), True
        except Exception as e:  # 调用失败就降级，不让程序崩
            return _local_template(row, note=f"（模型调用失败，已用本地模板：{e}）"), False
    # 没配密钥：本地模板
    return _local_template(row), False


def _local_template(row, note="（未配置 DEEPSEEK_API_KEY，用本地模板生成）"):
    hits = row["命中规则"]
    reason = f"该交易命中：{hits}。"
    if "规则1" in hits:
        reason += "凌晨时段出现大额消费，与持卡人日常作息不符，存在盗刷风险。"
    if "规则2" in hits:
        reason += "同一小时内连续多笔，疑似在测试卡片是否可用。"
    if "规则3" in hits:
        reason += "交易城市与该卡常用城市不一致，可能是异地盗刷。"
    suggestion = "建议立即电话联系持卡人核实本次交易，并确认卡片是否仍在本人手中。"
    return f"理由：{reason}\n建议：{suggestion}\n{note}"
