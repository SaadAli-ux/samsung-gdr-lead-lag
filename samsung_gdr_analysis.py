"""
Samsung GDR vs Korean shares: does London lead Seoul, and is the premium tradable?

Data: daily closes from Yahoo Finance (via yfinance), Jan 2025 - Nov 2026.
  005930.KS  Samsung Electronics, Korea Exchange (KRW)
  SMSN.IL    Samsung GDR, London Stock Exchange (USD); 1 GDR = 25 ordinary shares
  KRW=X      USD/KRW exchange rate
"""

import os

import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

START = "2025-01-01"
END = "2026-11-25"  # fixed end date so results don't change between runs (end date is exclusive)
SHARES_PER_GDR = 25

# --- Data ---------------------------------------------------------------
korea = yf.download("005930.KS", start=START, end=END)["Close"].squeeze().rename("Korea")
gdr = yf.download("SMSN.IL", start=START, end=END)["Close"].squeeze().rename("GDR")
fx = yf.download("KRW=X", start=START, end=END)["Close"].squeeze().rename("FX")
prices = pd.concat([korea, gdr, fx], axis=1, sort=True)

# --- Premium: GDR price vs the USD value of 25 Korean shares -------------
prices["implied"] = prices["Korea"] * SHARES_PER_GDR / prices["FX"]
prices["premium"] = (prices["GDR"] / prices["implied"] - 1) * 100

# --- Daily returns (Korea converted to USD) ------------------------------
prices["korea_usd"] = prices["Korea"] / prices["FX"]
prices["gdr_ret"] = prices["GDR"].pct_change(fill_method=None) * 100
prices["korea_ret"] = prices["korea_usd"].pct_change(fill_method=None) * 100
prices["korea_next"] = prices["korea_ret"].shift(-1)

# --- Lead-lag: does today's London return predict Korea's next return? --
# Seoul closes ~10 hours before London, so Korea's next close comes after London's close.
d = prices[["gdr_ret", "korea_next"]].dropna()
slope, intercept = np.polyfit(d["gdr_ret"], d["korea_next"], 1)
print(f"Slope: {slope}, Intercept: {intercept}")

# Robustness check: refit without the single most extreme point
extreme = (d["gdr_ret"].abs() + d["korea_next"].abs()).idxmax()
d_trim = d.drop(extreme)
slope_trim, _ = np.polyfit(d_trim["gdr_ret"], d_trim["korea_next"], 1)
print(f"Slope without most extreme point ({extreme.date()}): {slope_trim}")

print("Same-day corr:", prices["gdr_ret"].corr(prices["korea_ret"]))
print("Next-day corr:", prices["gdr_ret"].corr(prices["korea_ret"].shift(-1)))

# --- Mean reversion of the premium ---------------------------------------
# Regress the daily change in premium on yesterday's premium: change = a + b * lag
lag = prices["premium"].shift(1)
change = prices["premium"] - lag
d1 = pd.DataFrame({"lag": lag, "change": change}).dropna()
b, a = np.polyfit(d1["lag"], d1["change"], 1)
half_life = np.log(0.5) / np.log(abs(1 + b))  # b < -1 means deviations overshoot and flip sign each day
print(f"b: {b}")
print(f"Normal level: {-a/b}")
print(f"Half-life: {half_life}")
print("Mean premium (%):", prices["premium"].mean())

# --- Charts --------------------------------------------------------------
os.makedirs("images", exist_ok=True)

plt.figure()
plt.scatter(d["gdr_ret"], d["korea_next"], alpha=0.5)
x = np.linspace(d["gdr_ret"].min(), d["gdr_ret"].max(), 100)
plt.plot(x, slope * x + intercept, color="red", label=f"Fit: slope = {slope:.2f}")
plt.xlabel("GDR return today (%)")
plt.ylabel("Korea return next day (%)")
plt.title("Does London lead Korea? Samsung GDR vs next-day Korean return")
plt.legend()
plt.savefig("images/scatter.png", dpi=150, bbox_inches="tight")

fig, ax = plt.subplots(figsize=(10, 4))
prices["premium"].dropna().plot(ax=ax, title="Samsung GDR premium to Korean shares")
ax.axhline(0, color="black", linestyle="--", linewidth=1)
ax.set_ylabel("Premium (%)")
ax.set_xlabel("")
plt.savefig("images/premium.png", dpi=150, bbox_inches="tight")

plt.show()
