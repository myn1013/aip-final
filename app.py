"""信用卡可疑交易提醒助手 —— Streamlit 网页应用。

运行：streamlit run app.py
页面①：流水列表，可疑行标红
页面②：点某行看详情，模型写的说明
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# app.py 位于项目根，规则/模型模块在 app/ 子目录，显式加入路径
sys.path.insert(0, str(Path(__file__).resolve().parent / "app"))
from rules import flag_suspicious  # noqa: E402
from llm import explain_with_llm  # noqa: E402

st.set_page_config(page_title="信用卡可疑交易提醒助手", layout="wide")

CSV = Path(__file__).resolve().parent / "data" / "transactions.csv"


@st.cache_data
def load_rows():
    df = pd.read_csv(CSV, encoding="utf-8-sig")
    rows = df.to_dict("records")
    return flag_suspicious(rows)


rows = load_rows()
suspicious = [r for r in rows if r["可疑"]]

st.title("信用卡可疑交易提醒助手")
st.caption("方向② 交易与反欺诈 · 规则筛可疑，大模型写说明 · 数据为程序生成的假数据")

# ---------- 顶部统计 ----------
c1, c2, c3 = st.columns(3)
c1.metric("流水总数", len(rows))
c2.metric("可疑笔数", len(suspicious))
c3.metric("正常笔数", len(rows) - len(suspicious))

st.divider()

# ---------- ① 列表页 ----------
st.subheader("① 流水列表（可疑行已标红）")
view = pd.DataFrame(rows)[["时间", "卡尾号", "金额", "城市", "商户", "命中规则", "可疑"]]
st.dataframe(
    view.style.apply(lambda s: ["background:#ffe5e5" if s["可疑"] else "" for _ in s], axis=1),
    use_container_width=True,
    height=320,
)

# ---------- ② 详情页 ----------
st.subheader("② 可疑交易详情")
if not suspicious:
    st.info("没有可疑交易")
else:
    options = [f"#{i+1}  {r['时间']}  卡尾号 {r['卡尾号']}  ¥{r['金额']}"
               for i, r in enumerate(suspicious)]
    pick = st.selectbox("选择一笔可疑交易查看：", options)
    idx = options.index(pick)
    r = suspicious[idx]

    col_l, col_r = st.columns([1, 2])
    with col_l:
        st.markdown("**交易信息**")
        st.write("时间：", r["时间"])
        st.write("卡尾号：", r["卡尾号"])
        st.write("金额：", r["金额"], "元")
        st.write("城市：", r["城市"])
        st.write("商户：", r["商户"])
        st.write("命中规则：", r["命中规则"])
    with col_r:
        st.markdown("**模型写的说明**")
        text, from_llm = explain_with_llm(r)
        st.text_area("说明", text, height=160, label_visibility="collapsed")
        st.caption("来源：大模型（DeepSeek）" if from_llm else "来源：本地模板（未配置 DEEPSEEK_API_KEY）")
        st.code(text, language=None)
