# 60/40 MSCI Emerging Markets + Swiss Government Bonds – interactive backtest

Streamlit app for the 2270 Financial Modeling group assignment (Nova SBE), **Moodle group AJ**:
Lea Bonus (77755), Nadija Ramcilovic (80749), Risa Marika Celine Coutinho (80660), Elisa Elsner (83062), Andrea Galeano Riano (79551).

- **Live app:** https://em-swiss-6040-groupaj.streamlit.app
- **Repository:** https://github.com/Elisaa2601/Financial_Modeling-EM-Swiss_60-40
  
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

We used Claude as a coding assistant. The investment idea, the choice of the two ETFs and the client profile were our own decisions. AI was used to (i) check the Python code of our backtest notebook, (ii) write the code of the Streamlit app (app.py, backtest.py), and (iii) check that our results make sense.
We verified the output ourselves. We ran the notebook from start to finish in a fresh Colab session and applied the four data checks from Lecture 3 (shape, date range, missing values, plot). We also checked plausibility: the 60/40 return lies between the returns of its two assets, beta is close to the 0.6 equity weight, and our 2025 EM return in EUR is consistent with MSCI's published figure for the index in EUR. For the app, we confirmed that its default settings reproduce the notebook's performance table and tested extreme inputs (0% and 100% EM). All numbers in this prospectus come from our own runs of the code.

*Course project. Past performance does not predict future results; not investment advice.*
