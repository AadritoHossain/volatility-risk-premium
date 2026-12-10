"""Fixed-vintage SPX/VIX study. Run from the repository root."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

PRICE_URL = "https://raw.githubusercontent.com/vijinho/sp500/5cba04e51bf6657440cdcd8c9a841fdcf4c21da9/csv/sp500.csv"
VIX_URL = "https://raw.githubusercontent.com/datasets/finance-vix/bf4b77702f5981bc2896df8153de4a650a779db1/data/vix-daily.csv"
START = "2004-01-01"
DATA_END = "2018-12-21"
TEST_START = "2013-01-01"
HORIZON = 21


def load_series(price_source=PRICE_URL, vix_source=VIX_URL):
    """Read the pinned CSV schemas; do not redistribute vendor price files."""
    p = pd.read_csv(price_source, usecols=["Date", "Close"])
    v = pd.read_csv(vix_source, usecols=["DATE", "CLOSE"])
    def series(df, date, value):
        s = pd.Series(pd.to_numeric(df[value], errors="raise").to_numpy(),
                      index=pd.to_datetime(df[date]).dt.normalize())
        if s.index.has_duplicates or not np.isfinite(s).all() or (s <= 0).any():
            raise ValueError("Duplicate dates or nonpositive/nonfinite prices")
        return s.sort_index()
    return series(p, "Date", "Close"), series(v, "DATE", "CLOSE") / 100


def build_panel(prices, vix, start=START, end=DATA_END):
    """At each completed month end, keep past and future quantities distinct."""
    prices = prices.sort_index().loc[:end]
    if prices.index.has_duplicates or (prices <= 0).any() or not np.isfinite(prices).all():
        raise ValueError("Invalid price series")
    if vix.index.has_duplicates or (vix <= 0).any() or not np.isfinite(vix).all():
        raise ValueError("Invalid VIX series")
    logret = np.log(prices).diff()
    rows = []
    # The next observed trading day must be in a new calendar month.
    for i in range(42, len(prices) - HORIZON):
        date = prices.index[i]
        if date < pd.Timestamp(start) or date.to_period("M") == prices.index[i+1].to_period("M"):
            continue
        if date not in vix.index:
            raise ValueError(f"Missing VIX on month-end {date.date()}")
        implied = float(vix.loc[date]) ** 2
        past = 252 / 21 * float((logret.iloc[i-20:i+1] ** 2).sum())
        past42 = 252 / 42 * float((logret.iloc[i-41:i+1] ** 2).sum())
        future = 252 / 21 * float((logret.iloc[i+1:i+22] ** 2).sum())
        rows.append(dict(date=date, label_end=prices.index[i+21],
                         implied_variance=implied, trailing_variance=past,
                         trailing_variance42=past42, forward_variance=future,
                         signal=implied-past, signal42=implied-past42,
                         realized_gap=implied-future,
                         forward_return=float(prices.iloc[i+21]/prices.iloc[i]-1)))
    if not rows:
        raise ValueError("No complete monthly observations")
    return pd.DataFrame(rows).set_index("date")


def fit(panel, signal="signal"):
    return sm.OLS(panel["forward_return"], sm.add_constant(panel[[signal]],
                  has_constant="add")).fit(cov_type="HAC",
                  cov_kwds={"maxlags": 3, "use_correction": False})


def expanding_forecast(panel, test_start=TEST_START, min_train=60):
    """Train only on outcomes whose forward window has already ended."""
    rows = []
    for date, row in panel.loc[test_start:].iterrows():
        train = panel.loc[(panel.index < date) & (panel["label_end"] <= date)]
        if len(train) < min_train:
            continue
        m = fit(train)
        rows.append(dict(date=date, actual=row.forward_return,
                         forecast=m.params["const"]+m.params["signal"]*row.signal,
                         benchmark=train.forward_return.mean(),
                         train_n=len(train), last_label=train.label_end.max()))
    if not rows:
        raise ValueError("No out-of-sample forecasts")
    return pd.DataFrame(rows).set_index("date")


def summarize(panel, forecasts):
    gap = panel.realized_gap
    m = sm.OLS(gap, np.ones(len(gap))).fit(cov_type="HAC",
                  cov_kwds={"maxlags":3, "use_correction":False})
    def reg(p, signal="signal"):
        z = fit(p, signal)
        return dict(beta=float(z.params[signal]), intercept=float(z.params["const"]),
                    hac_se=float(z.bse[signal]), t=float(z.tvalues[signal]),
                    p=float(z.pvalues[signal]), r2=float(z.rsquared))
    a = float(np.mean((forecasts.actual-forecasts.forecast)**2))
    b = float(np.mean((forecasts.actual-forecasts.benchmark)**2))
    return dict(n=len(panel), first=str(panel.index[0].date()),
                last=str(panel.index[-1].date()),
                mean_implied_variance=float(panel.implied_variance.mean()),
                mean_forward_variance=float(panel.forward_variance.mean()),
                mean_realized_gap=float(gap.mean()), hac_se_gap=float(m.bse.iloc[0]),
                gap_ci95=m.conf_int().iloc[0].tolist(),
                positive_gap_fraction=float((gap>0).mean()),
                regression=reg(panel), sensitivity_42=reg(panel,"signal42"),
                early=reg(panel.loc[panel.index<TEST_START]),
                late=reg(panel.loc[panel.index>=TEST_START]),
                oos=dict(n=len(forecasts), rmse=float(np.sqrt(a)),
                         benchmark_rmse=float(np.sqrt(b)), r2=1-a/b))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spx", default=PRICE_URL)
    parser.add_argument("--vix", default=VIX_URL)
    parser.add_argument("--out", default="results/reproduction")
    args = parser.parse_args()
    prices, vix = load_series(args.spx, args.vix)
    panel = build_panel(prices, vix)
    forecasts = expanding_forecast(panel)
    summary = summarize(panel, forecasts)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    panel.to_csv(out/"monthly_panel.csv")
    forecasts.to_csv(out/"forecasts.csv")
    (out/"summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10,4))
    ax.plot(panel.index, panel.realized_gap*100, color="#25617b", lw=1)
    ax.axhline(0, color="gray", lw=.7)
    ax.set(ylabel="Annualized variance × 100", title="VIX² minus next 21-session realized variance")
    fig.tight_layout()
    fig.savefig(out/"realized_gap.png", dpi=160)
    plt.close(fig)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
