# Samsung GDR vs Korean Shares: Does London Lead Seoul?

Samsung Electronics trades in Seoul (005930.KS) and, as a Global Depositary Receipt, in London (SMSN.IL), where 1 GDR represents 25 ordinary shares. Seoul closes at about 06:30 UK time, roughly 10 hours before London closes, so the two prices are never set at the same moment.

This project asks two questions:

1. Does the London GDR's return today predict the Korean shares' return at the next Seoul close?
2. Is there a persistent premium or discount between the two that could be traded?

## Data

Daily closing prices from Yahoo Finance (via `yfinance`), January 2025 to 24 November 2026:

| Ticker | Instrument |
| --- | --- |
| `005930.KS` | Samsung Electronics, Korea Exchange (KRW) |
| `SMSN.IL` | Samsung GDR, London Stock Exchange (USD) |
| `KRW=X` | USD/KRW exchange rate |

## Method

- **Premium:** implied GDR price = Korean price × 25 ÷ USD/KRW, and premium = GDR price ÷ implied price − 1.
- **Lead–lag:** regress Korea's next-day return (in USD) on the GDR's return today.
- **Mean reversion:** regress the daily change in the premium on the previous day's premium, Δpₜ = a + b·pₜ₋₁, and estimate how quickly deviations die out.

## Results

| Measure | Value |
| --- | --- |
| Mean premium | −0.32% |
| Same-day return correlation | 0.57 |
| Next-day correlation (London today → Korea next) | 0.28 |
| Slope of the next-day regression | 0.33 (0.28 without the most extreme day) |
| R² of the next-day regression | ≈ 8% |
| Mean-reversion coefficient *b* | −1.11 |

![London return vs next-day Korean return](images/scatter.png)

![Samsung GDR premium to Korean shares](images/premium.png)

## Findings

- **London partly leads Korea.** A 1% move in the GDR is followed on average by a 0.33% move in the Korean shares at the next Seoul close. London trades while Seoul is shut, so it reacts to news first and Korea catches up the next morning.
- **The lead is not tradable.** Profiting from it would mean buying Korean shares at the previous close after seeing London move, which is impossible because Seoul is closed. (In the early 2000s some traders exploited this through mutual funds priced at stale foreign closes; funds now use fair-value pricing.)
- **There is no persistent premium.** The GDR trades close to fair value on average (−0.32%), and with *b* ≈ −1.1 a deviation fully reverses, and slightly overshoots, by the next close. The day-to-day premium is a timing effect, not a mispricing.
- **The premium became much more volatile in 2026.** Daily deviations were mostly within ±3% in 2025 but regularly reached ±5–15% in 2026, consistent with larger overnight moves in Samsung for London to price before Seoul.
- **The result is not driven by one outlier.** Removing the single most extreme day (30 July 2026) lowers the slope from 0.33 to 0.28.

## Limitations

- The three closing prices are taken at different times of day, including the FX rate, so the premium mixes genuine pricing differences with timing.
- Daily data only; UK and Korean market holidays leave some gaps.
- Transaction costs are not modelled, since no tradable signal was found.

## How to run

```bash
pip install -r requirements.txt
python samsung_gdr_analysis.py
```

The script prints the statistics above and saves both charts to `images/`.
