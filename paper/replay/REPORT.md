# Paper-trading replay on real data

Each book starts with $1,000 in cash and is stepped day by day: decisions use data through that close, orders fill at the next open with spread, impact and regulatory fees, dividends arrive as cash, sale proceeds settle T+1, and lots are tracked for tax. Simulated only; nothing is sent to a broker.

## PRIMARY

2025-01-02 to 2026-12-03 (482 sessions). Ending equity **$1,086.36** (SPY buy-and-hold $1,278.67; matched SPY/cash blend $1,275.13).

| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |
|---|---|---|---|---|
| Paper book | 4.43% | 14.48% | 0.12 | -19.07% |
| Engine on the same decisions (2 bp/side, adjusted prices) | 4.22% | 14.49% | 0.10 | -19.16% |
| Full-history backtest, same dates | 4.75% | 14.49% | 0.14 | -19.19% |
| Matched SPY/cash blend | 13.55% | 17.32% | 0.61 | -18.45% |

- Fills 95, missed 0; average execution cost 1.08 bp per side (max 1.40); fees $0.1745; dividends $26.54.
- Paper minus engine on the same decisions: +0.19% a year (tracking error 0.13%).
- H12 (execution cost within the 2 bp/side model): **holds** in simulation; only live fills can confirm it.
- Good-faith violations 0; halted: False .
- Pre-registered stop rules: drawdown -24.7%, 1391 days under water, 2.0 bp/side.

| Tax year | Short-term | Long-term | Dividends | Wash-sale disallowed (gross, rolled losses counted each time) | Est. tax (22%/15% assumed) |
|---|---|---|---|---|---|
| 2025 | $-82.17 | $0.00 | $13.88 | $242.89 | $-16.00 |
| 2026 | $77.49 | $0.00 | $12.67 | $0.02 | $18.95 |

## C1_vol_overlay

2025-01-02 to 2026-12-03 (482 sessions). Ending equity **$1,123.74** (SPY buy-and-hold $1,278.67; matched SPY/cash blend $1,254.49).

| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |
|---|---|---|---|---|
| Paper book | 6.29% | 12.40% | 0.26 | -12.42% |
| Engine on the same decisions (2 bp/side, adjusted prices) | 6.09% | 12.42% | 0.24 | -12.60% |
| Full-history backtest, same dates | 6.52% | 12.42% | 0.27 | -12.60% |
| Matched SPY/cash blend | 12.59% | 15.51% | 0.60 | -16.64% |

- Fills 491, missed 0; average execution cost 1.02 bp per side (max 1.38); fees $0.2814; dividends $25.34.
- Paper minus engine on the same decisions: +0.19% a year (tracking error 0.12%).
- H12 (execution cost within the 2 bp/side model): **holds** in simulation; only live fills can confirm it.
- Good-faith violations 0; halted: False .
- Pre-registered stop rules: drawdown -17.7%, 901 days under water, 2.0 bp/side.

| Tax year | Short-term | Long-term | Dividends | Wash-sale disallowed (gross, rolled losses counted each time) | Est. tax (22%/15% assumed) |
|---|---|---|---|---|---|
| 2025 | $2.34 | $0.00 | $13.60 | $293.23 | $2.55 |
| 2026 | $91.11 | $0.00 | $11.74 | $102.91 | $21.80 |
