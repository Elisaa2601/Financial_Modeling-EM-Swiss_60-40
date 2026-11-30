import pandas as pd
import streamlit as st

from backtest import load_live_data, load_snapshot, run_backtest

st.set_page_config(page_title='60/40 EM + Swiss Bonds', layout='wide')

REPO_URL = 'https://github.com/YOUR-USERNAME/YOUR-REPO'   # <- replace after creating the repo


@st.cache_data(ttl=24 * 3600, show_spinner='Downloading data from Yahoo Finance and FRED...')
def get_data():
    try:
        return load_live_data(), 'live (Yahoo Finance + FRED)'
    except Exception:
        try:
            return load_snapshot(), 'saved snapshot from our notebook run (live download unavailable)'
        except FileNotFoundError:
            st.error('Data download failed and no snapshot is available. Please reload the page in a minute.')
            st.stop()


# --- header -------------------------------------------------------------------
st.title('60% MSCI Emerging Markets / 40% Swiss Government Bonds')
st.caption('2270 Financial Modeling · Nova SBE · Group AJ · Backtest for a euro investor, 2011–2025. '
           'Past performance does not predict future results. This is a course project, not investment advice.')

# --- sidebar: the assumptions the user can change -------------------------------
st.sidebar.header('Change an assumption')
w_em = st.sidebar.slider('Share in MSCI Emerging Markets (%)', 0, 100, 60, 5,
                         help='The rest goes into Swiss government bonds. Our strategy: 60%.') / 100
cost = st.sidebar.slider('Trading cost per rebalancing trade (%)', 0.0, 1.0, 0.10, 0.05,
                         help='Charged on the value traded when the portfolio is reset to its target weights. Ours: 0.10%.') / 100
years = st.sidebar.slider('Sample period', 2011, 2025, (2011, 2025),
                          help='Calendar years included. Wealth starts at 1 EUR at the end of the year before.')
st.sidebar.markdown('---')
st.sidebar.markdown('**Defaults reproduce our notebook:** 60% EM, 0.10% cost, 2011–2025.')

data, source = get_data()
res = run_backtest(data, w_em=w_em, transaction_cost=cost, first_year=years[0], last_year=years[1])
names, table = res['names'], res['table']
p, b = table[names['ptf']], table[names['bmk']]

# --- headline numbers -----------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric('Ann. avg return', f"{p['Ann. avg return']:.1%}", f"{p['Ann. avg return'] - b['Ann. avg return']:+.1%} vs MSCI EM")
c2.metric('Ann. volatility', f"{p['Ann. volatility']:.1%}", f"{p['Ann. volatility'] - b['Ann. volatility']:+.1%} vs MSCI EM",
          delta_color='inverse')
c3.metric('Sharpe ratio', f"{p['Sharpe ratio']:.2f}", f"{p['Sharpe ratio'] - b['Sharpe ratio']:+.2f} vs MSCI EM")
c4.metric('Max drawdown', f"{p['Max drawdown']:.1%}", f"{p['Max drawdown'] - b['Max drawdown']:+.1%} vs MSCI EM")

# --- charts ---------------------------------------------------------------------
st.subheader('Growth of 1 EUR')
show = st.multiselect('Series', list(res['cum'].columns),
                      default=[names['ptf'], names['bmk']])
st.line_chart(res['cum'][show], y_label='EUR')

left, right = st.columns(2)
with left:
    st.subheader('Drawdown from previous peak')
    st.line_chart(res['dd'][[names['ptf'], names['bmk']]], y_label='loss')
with right:
    st.subheader('Calendar-year returns')
    st.bar_chart(res['yearly'][[names['ptf'], names['bmk']]], stack=False, y_label='return')

# --- performance table ------------------------------------------------------------
st.subheader('Performance measures')
pct_rows = ['Ann. avg return', 'Ann. volatility', 'Alpha (ann.)', 'Max drawdown']
shown = table.T.copy()
for col in shown.columns:
    if col in pct_rows:
        shown[col] = shown[col].map(lambda x: f'{x:.1%}')
    else:
        shown[col] = shown[col].map(lambda x: '–' if pd.isna(x) else f'{x:.2f}')
st.dataframe(shown)

st.markdown(
    f"Rebalancing back to target every month trades on average **{res['turnover']:.1%}** of the portfolio per year, "
    f"costing **{res['cost_per_year']:.3%}** per year at the chosen cost. "
    f"Without rebalancing, the EM share would have drifted to **{res['bh_final_em_weight']:.1%}** by the end of the sample.")

# --- methodology --------------------------------------------------------------------
with st.expander('Method and assumptions (same as our notebook)'):
    st.markdown(f"""
- **Assets:** iShares MSCI EM UCITS ETF (`EUNM.DE`, EUR) and iShares Swiss Domestic Government Bond 3-7 ETF
  (`CSBGC7.SW`, CHF, converted to EUR with `EURCHF=X`). Monthly adjusted closes from Yahoo Finance (`auto_adjust=True`).
- **Rule:** reset to the target weights at the start of every month. Cost = trading cost × value traded,
  where value traded = 2 × |drifted EM weight − target|, charged the month after the drift. The first purchase is free.
- **Buy-and-hold:** bought once at the target weights, never traded.
- **Risk-free rate:** ECB deposit facility rate (FRED `ECBDFR`), monthly average, divided by 1200.
- **Measures:** monthly simple returns; means ×12, volatility ×√12; Sharpe on excess returns;
  beta = cov/var against 100% MSCI EM (not annualized); alpha = mean excess return − beta × benchmark mean excess return, ×12;
  information ratio = alpha / σ(residual), ×12/√12; max drawdown from the high-water mark.
- **Data used now:** {source}.
- **Source code:** [{REPO_URL}]({REPO_URL})
""")
