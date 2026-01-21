import os
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from fredapi import Fred
from dotenv import load_dotenv
import pandas as pd

load_dotenv()
fred = Fred(api_key=os.getenv("FRED_API_KEY"))

# 设置时间范围
observation_start = "2006-01-01"
observation_end = "2026-01-20"

# file 不存在抓去取数据
if not os.path.exists("wti_cpi_dxy.csv"):
    # 1. 获取基础数据
    # DCOILWTICO: WTI 现货
    # CPIAUCSL: 消费者物价指数 (月度)
    # DTWEXBGS: 贸易加权美元指数 (日度)
    wti = fred.get_series(
        "DCOILWTICO",
        observation_start=observation_start,
        observation_end=observation_end,
    )
    cpi = fred.get_series(
        "CPIAUCSL", observation_start=observation_start, observation_end=observation_end
    )
    dxy = fred.get_series(
        "DTWEXBGS", observation_start=observation_start, observation_end=observation_end
    )
else:
    # 读取本地 CSV 文件
    df = pd.read_csv("wti_cpi_dxy.csv", index_col=0, parse_dates=True)
    wti = df["WTI_Nominal"]
    cpi = df["CPI"]
    dxy = df["DXY"]
# 保存数据CSV（可选）
df = pd.DataFrame({"WTI_Nominal": wti, "CPI": cpi, "DXY": dxy})
df.to_csv("wti_cpi_dxy.csv")


# 2. 数据对齐与处理
# 将所有数据存入一个 DataFrame
df = pd.DataFrame({"WTI_Nominal": wti, "CPI": cpi, "DXY": dxy})

# 逻辑：CPI 是月度数据，有很多空值，需要使用前向填充 (Forward Fill) 填满每一天
df["CPI"] = df["CPI"].ffill()
df["DXY"] = df["DXY"].ffill()

df["CPI"] = df["CPI"].round(2)
df["DXY"] = df["DXY"].round(2)

df_clean = df[["WTI_Nominal", "CPI", "DXY"]].dropna()
base_values = df_clean.iloc[0]

# 2. 计算归一化数据 (Base 100)
df_indexed = (df_clean / base_values) * 100

# 3. 绘制图 4 (使用 Plotly 实现你要求的悬浮交互)
fig4 = go.Figure()

# WTI 归一化曲线
fig4.add_trace(
    go.Scatter(
        x=df_indexed.index,
        y=df_indexed["WTI_Nominal"],
        name="WTI (Indexed)",
        line=dict(color="royalblue", width=2),
    )
)

# CPI 归一化曲线 (通胀基准线)
fig4.add_trace(
    go.Scatter(
        x=df_indexed.index,
        y=df_indexed["CPI"],
        name="CPI (Inflation Benchmark)",
        line=dict(color="red", width=3, dash="dot"),
    )
)

# DXY 归一化曲线 (美元强弱)
fig4.add_trace(
    go.Scatter(
        x=df_indexed.index,
        y=df_indexed["DXY"],
        name="DXY (USD Index)",
        line=dict(color="green", width=1.5, dash="dash"),
    )
)

# 4. 交互与布局设置
fig4.update_layout(
    title=f"图 4: WTI vs CPI vs DXY 归一化对比 (起始点 {df_indexed.index[0].year} = 100)",
    xaxis_title="Date",
    yaxis_title="Normalized Value (Base 100)",
    hovermode="x unified",  # 关键：指针悬浮时同时对比三者倍数
    template="plotly_white",
)

# 增加一条 100 水平参考线
fig4.add_hline(y=100, line_dash="solid", line_color="black", opacity=0.5)

fig4.show()

plt.tight_layout()
plt.show()
