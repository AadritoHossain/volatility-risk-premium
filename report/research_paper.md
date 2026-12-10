# Implied and realized variance: Evidence from SPX options and equity returns

**Aadrito Hossain | Independent working paper | Research revision, December 2026**

## Abstract

This study separates a single SPY option calibration from a historical S&P 500 variance-premium experiment. The first reproduces a 28-day, near-the-money European Black–Scholes call inversion from the original February 2026 notebook (11.09% annualized implied volatility under a zero-dividend, 5% rate assumption). The second uses 178 month-end observations from January 2004 through October 2018, combining the VIX with daily S&P 500 price-index returns. The mean ex-post annualized variance gap is 0.006305 (81.46% positive observations; HAC 95% confidence interval −0.004110 to 0.016720). A trailing-variance proxy is positively associated with subsequent 21-session returns in the full sample (HAC t = 4.77), but expanding-window out-of-sample R² is only 0.91%. The evidence supports a conditional association, not a dependable trading rule.

## 1. Research question and literature

Does option-implied variance exceed subsequently realized variance, and does a signal observable at month-end explain the next 21 trading sessions of S&P 500 returns? Bollerslev, Tauchen and Zhou (2009) motivate the distinction between implied and realized variation. This project is a simplified, daily-data replication-style experiment, not an exact reproduction of their quarterly excess-return analysis. Black and Scholes (1973) provides the option-pricing baseline.

## 2. SPY option calibration: a separate case study

For a European call with continuous dividend yield q, C = S exp(−qT) N(d1) − K exp(−rT) N(d2), where d1 = [ln(S/K)+(r−q+σ²/2)T]/(σ√T) and d2 = d1−σ√T. Brent inversion solves C(σ)−mid = 0. A valid interior midpoint lies strictly between max(S exp(−qT)−K exp(−rT),0) and S exp(−qT).

The archived notebook records S = 691.9600, K = 692, bid = 9.82, ask = 9.84, T = 28/365 and assumed r = 0.05, q = 0. The reported midpoint 9.83 gives IV = 0.11088146; independent numerical recalculation reproduces it. With hypothetical q = 1.2%, holding other inputs fixed, IV becomes 11.55%. This is sensitivity, not a measured dividend yield. Exact quote synchronization and underlying price adjustment cannot be established from the saved notebook. SPY options are American-style and distribute dividends, so European pricing is an approximation. The new implementation includes dividend yield, puts, explicit rejection reasons, and bid/ask validation; no fresh options chain was collected. One maturity's strike curve is a smile, not a complete surface.

## 3. Historical data and design

Historical SPX price-index closes are from the archived vijinho/sp500 CSV (originally sourced from Yahoo Finance; snapshot ends 2018-12-21). VIX daily closes are from the datasets/finance-vix mirror of Cboe data. Both raw URLs are pinned by commit in the Python implementation. The fixed period begins in 2004, after the VIX methodology revision, and ends with the last month-end that has all 21 following trading sessions in the archive. The data cover 178 month-ends; 108 precede 2013 and 70 are in the 2013–2018 evaluation period. No VIX observations are missing on the underlying price calendar in the loaded 2003–2018 slice. Price returns exclude dividends and are not excess returns. No raw vendor data are redistributed here. The historical sample is intentionally archival, not evidence about current markets.

Let l_j = ln(P_j/P_(j−1)). Define:

- Implied annualized variance I_t = (VIX_t/100)².
- Trailing variance B_t = (252/21) Σ_(j=t−20)^t l_j², known at time t.
- Forward realized variance F_t = (252/21) Σ_(j=t+1)^(t+21) l_j².
- Ex-post gap G_t = I_t − F_t, an observable realization of a variance-premium proxy, not a tradable signal at t.
- Predictive proxy X_t = I_t − B_t, using only information available at t.
- Target Y_t = P_(t+21)/P_t − 1, a forward simple price return.

VIX reflects approximately 30 calendar days of SPX option-implied variance; 21 sessions approximate that horizon. The true ex-ante premium is risk-neutral expected variance minus physical expected variance; neither the trailing estimator nor a single realized outcome is that unobservable expectation. Daily squared returns approximate integrated variance and miss intraday movements. The annualization conventions and horizons are approximate.

## 4. Hypotheses and statistical methods

H1: mean G_t > 0 (report two-sided 95% confidence interval). H2: X_t is positively associated with Y_t in the linear regression Y_t = α + β X_t + ε_t. Estimate OLS with Newey–West HAC standard errors (Bartlett weights, three lags, no small-sample correction) to allow for serial dependence and overlapping horizons. H3: a forecast from X_t improves on the expanding historical-mean benchmark. Train using only observations whose 21-session labels have matured by the forecast date; start evaluation in January 2013. Compute R²_OOS = 1 − SSE_model/SSE_mean. Sensitivity: replace 21-session trailing variance with 42-session variance; split the full sample at 2013. These are exploratory tests, not preregistered; no multiple-testing correction or causal interpretation.

## 5. Results

| Measure | Value |
|---|---:|
| Historical month-ends | 178 |
| Mean implied annualized variance | 0.040810 |
| Mean forward realized variance | 0.034505 |
| Mean realized gap | 0.006305 |
| Positive realized gap | 81.46% |
| HAC standard error of mean gap | 0.005314 |
| HAC 95% CI | [−0.004110, 0.016720] |

The positive frequency does not establish statistical significance of the mean: the interval includes zero, consistent with occasional large negative gaps.

| Regression | β | HAC SE | HAC t | R² |
|---|---:|---:|---:|---:|
| Full sample, 21-day trailing | 0.5104 | 0.1071 | 4.77 | 16.73% |
| Full sample, 42-day trailing | 0.3784 | 0.0940 | 4.02 | 6.93% |
| 2004–2012 | 0.5142 | 0.1107 | 4.64 | 20.96% |
| 2013–2018 | 0.4333 | 0.3368 | 1.29 | 1.52% |

A 0.01 increase in the annualized variance signal corresponds to roughly 0.51 percentage points higher fitted 21-session return in the full sample, not a guaranteed realized return. The later subsample is much weaker.

| Expanding forecast, 2013–2018 | Result |
|---|---:|
| Forecasts | 70 |
| Model RMSE | 3.1018% |
| Historical mean RMSE | 3.1160% |
| Out-of-sample R² | 0.9113% |

Out-of-sample improvement is marginal; no formal forecast-comparison test, transaction-cost study, or trading backtest is claimed. The held-out period is a chronological evaluation, not a genuinely prospective test.

## 6. Reproducibility and limitations

The original notebook, report and PDF are preserved as archival learning artifacts, not the revised paper. The historical figures above were independently computed from the pinned CSV contents in a separate calculation; the companion Python script implements the same equations, windows and HAC estimator. Exact full-data Python execution still requires a network-enabled environment (or locally downloaded CSVs). Synthetic tests are provided; no live options chain or post-2018 result is claimed. Reproduction instructions and benchmark values appear in the repository. Potential limitations include archived third-party data provenance, daily sampling, variance forecast error, sample dependence, overlapping windows, and omitted risk-free rate and dividends. The in-sample relationship may be dominated by stress observations. A modern-period replication and genuine point-in-time option panels are natural next steps.

## 7. Conclusion

The ex-post implied-minus-realized variance gap was positive in most sampled months, but its estimated mean is imprecise. A simple trailing-variance proxy has a positive in-sample relationship with future index returns, yet generalizes only weakly to the later expanding-window evaluation. The appropriate conclusion is that implied variance is a useful research variable worth further validation, not established evidence of trading alpha.

## References and data

- Black, F., & Scholes, M. (1973). The Pricing of Options and Corporate Liabilities. *Journal of Political Economy*, 81(3), 637–654. https://doi.org/10.1086/260062
- Bollerslev, T., Tauchen, G., & Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies*, 22(11), 4463–4492. https://doi.org/10.1093/rfs/hhp008
- Cboe Global Markets. VIX Index historical data. https://www.cboe.com/tradable_products/vix/vix_historical_data/
- SPX price archive: https://github.com/vijinho/sp500/tree/5cba04e51bf6657440cdcd8c9a841fdcf4c21da9
- VIX data mirror: https://github.com/datasets/finance-vix/tree/bf4b77702f5981bc2896df8153de4a650a779db1

**Transparency:** The original project disclosed AI assistance in debugging and writing. This December 2026 revision was also developed with substantial AI assistance, including research design, code, calculations, and drafting. The author should review and independently reproduce the results before presenting the revision as personal research. This is a working paper, not peer-reviewed research.
