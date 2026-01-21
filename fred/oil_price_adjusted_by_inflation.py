import os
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
    df = pd.read_csv("wti_cpi_dxy.csv", index_col=0, parse_dates=True)
    wti = df["WTI_Nominal"]
    cpi = df["CPI"]
    dxy = df["DXY"]
df = pd.DataFrame({"WTI_Nominal": wti, "CPI": cpi, "DXY": dxy})
df.to_csv("wti_cpi_dxy.csv")

df = pd.DataFrame({"WTI_Nominal": wti, "CPI": cpi, "DXY": dxy})
df["CPI"] = df["CPI"].ffill()
df["DXY"] = df["DXY"].ffill()
df["CPI"] = df["CPI"].round(2)
df["DXY"] = df["DXY"].round(2)

# 逻辑：通胀调整建议用最新值 (Current purchasing power)
latest_cpi = df["CPI"].iloc[-1]
df["WTI_Real_Value"] = (df["WTI_Nominal"] / df["CPI"]) * latest_cpi
# 逻辑：汇率对冲建议用起始值 (Fixed currency reference)
base_dxy = df["DXY"].dropna().iloc[0]
df["WTI_DXY_Neutral"] = (df["WTI_Real_Value"] / df["DXY"]) * base_dxy

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

# --- 第一组图：油价对比 ---
ax1.plot(df.index, df["WTI_Nominal"], label="WTI", color="royalblue", alpha=0.8)
# 通胀调整后
ax1.plot(
    df.index,
    df["WTI_Real_Value"],
    label="WTI Adjusted (Real)",
    color="orange",
)
# 汇率对冲后
ax1.plot(
    df.index,
    df["WTI_DXY_Neutral"],
    label="WTI DXY Neutralized",
    color="green",
)


ax1.set_title("WTI Crude Oil Prices: Nominal vs. Inflation Adjusted", fontsize=14)
ax1.set_ylabel("Price (USD)")
ax1.legend()
ax1.grid(True, alpha=0.3)


# --- 第二组图：归一化后的 DXY 与 CPI ---
# 逻辑：将量纲不同的指数对齐到 100，观察购买力与汇率的相对变动

base_row = df.dropna().iloc[0]

# 计算归一化数据：(当前值 / 基期值) * 100
dxy_indexed = (df["DXY"] / base_row["DXY"]) * 100
cpi_indexed = (df["CPI"] / base_row["CPI"]) * 100

ax2.plot(
    df.index, dxy_indexed, label="DXY (Indexed, Base=100)", color="green", alpha=0.7
)
ax2.plot(df.index, cpi_indexed, label="CPI (Indexed, Base=100)", color="red", alpha=0.7)

ax2.set_title("Normalized DXY and CPI (Base 100 at 2016)", fontsize=14)
ax2.set_ylabel("Relative Growth (Base 100)")
ax2.set_xlabel("Year")

# 在 100 的位置画一条水平基准线，方便观察是升值还是贬值
ax2.axhline(100, color="black", linewidth=0.8, linestyle="--")

ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()
