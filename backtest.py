"""Calculations for the 60/40 MSCI EM + Swiss government bond app.

Every formula is copied from our notebook (Assignment.ipynb, Steps 2-15),
so that with the default settings the app reproduces the notebook's numbers.
"""
import os
import numpy as np
import pandas as pd

# --- Step 2: assumptions (defaults = notebook) -------------------------------
START = '2010-12-01'
END = '2025-12-31'
EM_TICKER = 'EUNM.DE'      # iShares MSCI EM UCITS ETF (Acc), Xetra, EUR
BOND_TICKER = 'CSBGC7.SW'  # iShares Swiss Domestic Government Bond 3-7 ETF, SIX, CHF
FX_TICKER = 'EURCHF=X'     # Swiss francs per 1 euro
FRED_URL = ('https://fred.stlouisfed.org/graph/fredgraph.csv?id=ECBDFR'
            '&cosd=2010-12-01&coed=2025-12-31&fq=Monthly&fam=avg')
SNAPSHOT = os.path.join(os.path.dirname(__file__), 'data', 'snapshot.csv')


def load_live_data():
    """Steps 3-9 of the notebook: Yahoo Finance prices + FRED ECB rate."""
    import yfinance as yf

    def close(ticker):
        s = yf.download(ticker, start=START, end=END, interval='1mo',
                        auto_adjust=True, progress=False)['Close'][ticker]
        return s.tz_localize(None)

    em = close(EM_TICKER)
    bond_chf = close(BOND_TICKER)
    eurchf = close(FX_TICKER)
    bond_eur = bond_chf / eurchf                       # CHF price / (CHF per EUR)

    prices = pd.DataFrame({'MSCI EM': em, 'Swiss bonds': bond_eur}).dropna()
    ecb = pd.read_csv(FRED_URL, index_col=0, parse_dates=True)
    data = prices.copy()
    data['rf'] = ecb['ECBDFR'] / 100 / 12
    if len(data) < 24 or data['rf'].isna().any():
        raise ValueError('Live download incomplete')
    return data


def load_snapshot():
    """Fallback: the same data, saved once from our notebook run in Colab."""
    return pd.read_csv(SNAPSHOT, index_col=0, parse_dates=True)


def run_backtest(data, w_em=0.6, transaction_cost=0.001, first_year=2011, last_year=2025):
    """Steps 8-15 of the notebook for a given EM weight, cost and sample window."""
    weights = np.array([w_em, 1 - w_em])

    # sample window: wealth starts at 1 in December of the year before first_year
    data = data.loc[f'{first_year - 1}-12-01':f'{last_year}-12-31']
    prices = data[['MSCI EM', 'Swiss bonds']]

    # Step 8: simple monthly returns, first row = 0 so wealth starts at 1
    rets = prices / prices.shift(1) - 1
    rets.iloc[0] = 0
    rf = data['rf']

    # Step 10: monthly-rebalanced portfolio
    r_em = rets['MSCI EM']
    r_ch = rets['Swiss bonds']
    r_ptf_gross = pd.Series(np.dot(rets[['MSCI EM', 'Swiss bonds']], weights), index=rets.index)

    # Step 11: transaction costs of rebalancing, paid next month
    w_em_end = weights[0] * (1 + r_em) / (1 + r_ptf_gross)
    traded = 2 * (w_em_end - weights[0]).abs()
    tc = traded.shift(1) * transaction_cost
    tc.iloc[0] = 0
    r_ptf = r_ptf_gross - tc

    # Step 12: buy-and-hold, never rebalanced, no costs
    cum_em = (1 + r_em).cumprod()
    cum_ch = (1 + r_ch).cumprod()
    cum_bh = weights[0] * cum_em + weights[1] * cum_ch
    r_bh = cum_bh / cum_bh.shift(1) - 1
    r_bh.iloc[0] = 0

    # Step 13: growth of 1 EUR
    pct = f'{w_em:.0%}/{1 - w_em:.0%}'
    names = {'ptf': f'{pct} portfolio (monthly rebalanced, net)',
             'bmk': 'Benchmark: 100% MSCI EM',
             'bond': '100% Swiss bonds (EUR)',
             'bh': f'{pct} buy-and-hold'}
    cum = pd.DataFrame({names['ptf']: (1 + r_ptf).cumprod(),
                        names['bmk']: cum_em,
                        names['bond']: cum_ch,
                        names['bh']: cum_bh})

    # Step 14: performance measures
    table = pd.DataFrame({
        names['ptf']: performance(r_ptf, r_em, rf),
        names['bmk']: performance(r_em, r_em, rf),
        names['bond']: performance(r_ch, r_em, rf),
        names['bh']: performance(r_bh, r_em, rf)})

    # Step 15: calendar-year returns
    dec = cum[cum.index.month == 12]
    yearly = dec / dec.shift(1) - 1
    yearly.index = dec.index.year
    yearly = yearly.iloc[1:]

    # Step 16: drawdowns
    dd = (cum - cum.cummax()) / cum.cummax()

    return {'cum': cum, 'table': table, 'yearly': yearly, 'dd': dd, 'names': names,
            'turnover': 12 * traded.iloc[1:].mean(),
            'cost_per_year': 12 * tc.iloc[1:].mean(),
            'bh_final_em_weight': (weights[0] * cum_em / cum_bh).iloc[-1]}


def performance(r, bmk, rf):
    """Step 14, identical to the notebook."""
    wealth = (1 + r).cumprod()
    r, bmk, rf = r.iloc[1:], bmk.iloc[1:], rf.iloc[1:]
    ex = r - rf
    ex_b = bmk - rf
    beta = ex.cov(ex_b) / ex_b.var()
    alpha = ex.mean() - beta * ex_b.mean()
    eps = ex - alpha - beta * ex_b
    hwm = wealth.cummax()
    if eps.std() > 1e-10:
        ir = (12 * alpha) / (np.sqrt(12) * eps.std())
    else:
        ir = np.nan
    return {'Ann. avg return': 12 * r.mean(),
            'Ann. volatility': np.sqrt(12) * r.std(),
            'Sharpe ratio': (12 * ex.mean()) / (np.sqrt(12) * ex.std()),
            'Alpha (ann.)': 12 * alpha,
            'Beta': beta,
            'Information ratio': ir,
            'Max drawdown': ((wealth - hwm) / hwm).min()}
