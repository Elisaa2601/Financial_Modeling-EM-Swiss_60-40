# 60/40 MSCI Emerging Markets + Swiss Government Bonds – interactive backtest

Streamlit app for the 2270 Financial Modeling group assignment (Nova SBE), **Moodle group AJ**:
Lea Bonus (77755), Nadija Ramcilovic (80749), Risa Marika Celine Coutinho (80660), Elisa Elsner (83062), Andrea Galeano Riano (79551).

- **Live app:** https://YOUR-APP.streamlit.app  <!-- replace after deploying -->
- **Repository:** https://github.com/YOUR-USERNAME/YOUR-REPO  <!-- replace -->

## What the app does

It backtests our strategy for a euro investor: a share in the iShares MSCI EM UCITS ETF (`EUNM.DE`) and the rest in the
iShares Swiss Domestic Government Bond 3-7 ETF (`CSBGC7.SW`, converted from CHF to EUR), rebalanced every month, against a
100% MSCI EM benchmark. The user can change:

| Assumption | Default (= our notebook) |
|---|---|
| Share in MSCI Emerging Markets | 60% |
| Trading cost per rebalancing trade | 0.10% |
| Sample period | 2011–2025 |

The app shows growth of 1 EUR, drawdowns, calendar-year returns, the performance measures from the prospectus
(annualized average return, volatility, Sharpe ratio, alpha, beta, information ratio, max drawdown) and turnover.

## Consistency with the notebook

`backtest.py` contains the notebook's formulas (Steps 2–16 of `Assignment.ipynb`) without changes. With the default
settings the app reproduces the notebook's performance table. Data: Yahoo Finance via `yfinance` (monthly, `auto_adjust=True`)
and the ECB deposit facility rate from FRED (`ECBDFR`). If the live download fails (for example a Yahoo rate limit), the app
uses `data/snapshot.csv`, which contains the same data saved from our notebook run; the app states which source it is using.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py` – the user interface (Streamlit)
- `backtest.py` – data download and all calculations
- `requirements.txt` – Python packages
- `data/snapshot.csv` – fallback copy of the notebook's data

## Use of AI

The app code was written with the help of Claude (Anthropic). We checked it by comparing the app's default output with the
notebook's performance table, testing extreme inputs (0% and 100% EM, one-year samples), and reading every formula against
the notebook.

*Course project. Past performance does not predict future results; not investment advice.*
