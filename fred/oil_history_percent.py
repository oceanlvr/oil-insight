import seaborn as sns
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

# ==============================
# 逻辑：将 WTI_DXY_Neutral 与其自身的所有历史数据进行比较
df["WTI_DXY_Neutral_Percentile"] = df["WTI_DXY_Neutral"].rank(pct=True)

# 2. 获取最新一天的分位点
latest_percentile = df["WTI_DXY_Neutral_Percentile"].iloc[-1]
current_value = df["WTI_DXY_Neutral"].iloc[-1]

print(f"当前 DXY 中性油价为: ${current_value:.2f}")
print(f"当前处于历史的: {latest_percentile:.2%}")


plt.figure(figsize=(8, 4))
# 绘制汇率对冲油价的分布情况
sns.histplot(df["WTI_DXY_Neutral"].dropna(), kde=True, color="green", alpha=0.3)
# 标记当前位置
plt.axvline(
    current_value, color="red", linestyle="--", label=f"Current: ${current_value:.2f}"
)
plt.title(
    f"Distribution of WTI DXY-Neutral Price (Current Percentile: {latest_percentile:.2%})"
)
plt.xlabel("Neutral Price (USD)")
plt.legend()
plt.show()
# ==============================
