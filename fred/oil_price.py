import os
import matplotlib.pyplot as plt
from fredapi import Fred
from dotenv import load_dotenv
import pandas as pd

load_dotenv()
fred = Fred(api_key=os.getenv("FRED_API_KEY"))

observation_start = "1980-01-01"
observation_end = "2026-01-20"
# WTI 现货 ID: DCOILWTICO
# Brent 现货 ID: DCOILBRENTEU
wti_spot_name = "DCOILWTICO"
brent_spot_name = "DCOILBRENTEU"

wti_spot = fred.get_series(
    wti_spot_name, observation_start=observation_start, observation_end=observation_end
)
brent_spot = fred.get_series(
    brent_spot_name,
    observation_start=observation_start,
    observation_end=observation_end,
)

spot_prices = pd.DataFrame({"WTI": wti_spot, "Brent": brent_spot})

plt.figure(figsize=(12, 6))
spot_prices.plot(ax=plt.gca(), title="WTI vs Brent Crude Oil Spot Prices (Since 1990)")
plt.ylabel("Price (USD per Barrel)")
plt.grid(True, alpha=0.3)
plt.show()
