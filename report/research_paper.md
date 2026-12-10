# Implied and realized variance: Evidence from SPX options and equity returns

Aadrito Hossain — December 2026 | Working paper

## Abstract

This paper examines the difference between option-implied variance and subsequent realized variance, and whether that difference can be used to forecast equity returns. The historical analysis covers 178 month-ends between January 2004 and October 2018. Implied variance is estimated from the VIX, while realized variance is calculated from daily S&P 500 index returns over the following 21 trading sessions. Implied variance exceeded realized variance in 81.46% of the observations. The average difference was 0.006305, although its 95% confidence interval includes zero. A regression using the difference between implied and trailing realized variance produced an in-sample R² of 16.73%. In an expanding-window forecast exercise, the improvement over the historical mean was small, with an out-of-sample R² of 0.91%. The paper also includes a separate SPY option pricing example using Black–Scholes–Merton.

## 1. Introduction

The price of an option depends in part on how much the underlying asset is expected to fluctuate before expiration. Implied volatility gives a way of expressing that component of the price. Realized volatility, by contrast, can be calculated from returns after the period has ended. The two measures need not agree, and their difference is of interest when studying the compensation investors require for bearing variance risk.

The main question in this paper is whether the information in implied variance helps explain future equity returns. Bollerslev, Tauchen and Zhou (2009) study the relationship between the variance risk premium and expected stock returns. The analysis here draws on their approach, but uses daily index returns and a shorter forecast horizon rather than attempting to reproduce their quarterly excess-return results. Black and Scholes (1973) provide the starting point for the option pricing example.

## 2. Option pricing and implied volatility

The Black–Scholes–Merton price of a European call with continuous dividend yield q is

C = S exp(−qT) N(d1) − K exp(−rT) N(d2),

where d1 = [ln(S/K) + (r − q + σ²/2)T]/(σ√T) and d2 = d1 − σ√T.

Here S is the underlying price, K is the strike, T is time to maturity in years, r is the continuously compounded risk-free rate, σ is annualized volatility and N is the standard normal cumulative distribution function. To estimate implied volatility, Brent's method solves C(σ) − mid = 0, where mid is the average of the bid and ask. The midpoint must lie strictly between max(S exp(−qT) − K exp(−rT), 0) and S exp(−qT) for an interior European implied volatility solution.

A near-the-money SPY call recorded in the February 2026 notebook provides a numerical example.

| Input | Value |
|---|---:|
| Underlying price | 691.9600 |
| Strike | 692 |
| Bid | 9.82 |
| Ask | 9.84 |
| Midpoint | 9.83 |
| Time to maturity | 28/365 years |
| Assumed risk-free rate | 5% |
| Assumed dividend yield | 0% |
| Calculated implied volatility | 11.0881% |

The dividend assumption matters. Setting q to 1.2%, with the other inputs unchanged, raises the implied volatility to 11.55%. This is a sensitivity calculation rather than an estimate of the actual dividend yield. SPY options are American-style and the ETF pays dividends, so the European model is only a benchmark in this case. The saved quotes do not establish exact synchronization between the option and underlying prices or how the underlying price was adjusted.

The Python pricing module also supports puts and checks for invalid or wide bid-ask spreads and violations of European price bounds. The example uses existing notebook data. No new option chain was collected, and a single expiration does not constitute a full volatility surface.

## 3. Data and variable construction

For the historical analysis, daily S&P 500 price-index closes come from the vijinho/sp500 archive, which ends on December 21, 2018. Daily VIX closes come from the datasets/finance-vix mirror of Cboe data. The repository specifies the exact commits used for both sources. The sample starts in 2004, following the change in VIX methodology in 2003. October 2018 is the final usable month-end because a complete 21-session forward window is required.

There are 178 month-end observations, of which 108 occur before 2013. The remaining 70 form the forecast evaluation period. No VIX observations were missing on the loaded S&P 500 trading calendar from 2003 to 2018. The index returns are price returns, so they exclude dividends and are not measured in excess of a risk-free rate.

Let l_j = ln(P_j/P_(j−1)), where P_j is the index close on trading day j. The following quantities are calculated at each month-end t:

- Implied annualized variance: I_t = (VIX_t/100)².
- Trailing realized variance: B_t = (252/21) Σ_(j=t−20)^t l_j².
- Forward realized variance: F_t = (252/21) Σ_(j=t+1)^(t+21) l_j².
- Ex-post variance gap: G_t = I_t − F_t.
- Forecast signal: X_t = I_t − B_t.
- Forward simple return: Y_t = P_(t+21)/P_t − 1.

The distinction between G_t and X_t is important. G_t can be calculated only after the next 21 trading sessions have passed. X_t is already available at the month-end close and can therefore be used in a forecast without using future returns as inputs.

Neither quantity directly measures the theoretical variance risk premium, which is the difference between risk-neutral and physical conditional expectations of future variance. VIX squared approximates the former, while trailing realized variance is a simple proxy for the latter. The VIX horizon is approximately 30 calendar days, and 21 trading sessions are used here as an approximation. Squared daily returns also omit intraday price movements.

## 4. Statistical methods

Three hypotheses guide the analysis:

- H1: The population mean of G_t is positive.
- H2: The slope coefficient on X_t in a regression of subsequent returns is positive.
- H3: Forecasts based on X_t produce lower mean squared errors than an expanding historical-mean forecast.

For H1, the sample mean is reported with a two-sided 95% confidence interval. For H2, the model is

Y_t = α + β X_t + ε_t.

The regression is fitted by ordinary least squares. Newey–West heteroskedasticity and autocorrelation consistent (HAC) standard errors use Bartlett weights and three lags, without a small-sample correction. This allows for dependence between observations, including the possibility that adjacent forward return windows overlap.

For H3, the model is re-estimated at each month-end from January 2013 onward. A training observation is included only once its forward return window has ended. The benchmark is the mean return calculated over the same training observations. Forecast accuracy is measured using root mean squared error and

R²_OOS = 1 − SSE_model/SSE_mean.

The regression is also estimated using 42 trading sessions of trailing variance, annualized by 252/42, and separately for 2004–2012 and 2013–2018. These tests are exploratory. They were not preregistered and no adjustment for multiple testing is made.

## 5. Empirical results

### 5.1 Implied variance and subsequent realized variance

| Measure | Value |
|---|---:|
| Historical month-ends | 178 |
| Mean implied annualized variance | 0.040810 |
| Mean forward realized variance | 0.034505 |
| Mean realized gap | 0.006305 |
| Positive realized gap | 81.46% |
| HAC standard error of mean gap | 0.005314 |
| HAC 95% CI | [−0.004110, 0.016720] |

Although implied variance was higher in most months, the average difference is relatively small compared with its standard error. Large negative gaps can offset many positive observations. The confidence interval includes zero, so the sample does not establish that the mean gap is positive at the conventional two-sided 5% significance level.

### 5.2 Return regression

| Regression | β | HAC SE | HAC t | R² |
|---|---:|---:|---:|---:|
| Full sample, 21-day trailing | 0.5104 | 0.1071 | 4.77 | 16.73% |
| Full sample, 42-day trailing | 0.3784 | 0.0940 | 4.02 | 6.93% |
| 2004–2012 | 0.5142 | 0.1107 | 4.64 | 20.96% |
| 2013–2018 | 0.4333 | 0.3368 | 1.29 | 1.52% |

The full-sample coefficient suggests that an increase of 0.01 in the annualized variance signal is associated with a fitted forward return approximately 0.51 percentage points higher. Changing the trailing variance window to 42 sessions reduces the explanatory power of the model. The difference between the two subperiods is also notable: R² falls from 20.96% in the earlier period to 1.52% in the later one. The latter slope estimate is less precise.

### 5.3 Forecast evaluation

| Expanding forecast, 2013–2018 | Result |
|---|---:|
| Forecasts | 70 |
| Model RMSE | 3.1018% |
| Historical mean RMSE | 3.1160% |
| Out-of-sample R² | 0.9113% |

The model performs slightly better than the historical mean, but the reduction in forecast error is small. The in-sample regression results alone would give an overly optimistic impression of its predictive value. No formal test of the difference in forecast errors has been conducted, so the economic or statistical significance of the improvement remains uncertain.

## 6. Limitations and reproduction

A major limitation is the historical sample. The data end in 2018 and do not include the subsequent pandemic or interest-rate cycle. The price series is obtained from a third-party archive, rather than a direct institutional data feed. Using daily observations also limits the accuracy of the realized variance estimate. The stronger relationship in the early years may be influenced by market stress, which warrants further investigation.

The forecast uses a historical split, not a prospectively collected test period. It does not include transaction costs, dividends or financing costs, and there is no trading strategy backtest. These omissions matter if the goal is to translate a forecasting result into actual investment performance.

The reference results were calculated separately from the pinned CSV files. The companion Python pipeline and synthetic unit tests are provided in the repository, but full end-to-end execution of that pipeline has not yet been verified. The README gives the commands for reproducing the analysis and comparing the output with the reference values.

## 7. Conclusion

The results are mixed. Implied variance exceeded subsequent realized variance in most observations, but the mean gap is estimated with considerable uncertainty. The trailing-variance signal has a positive association with future returns over the full sample. Its performance in the later forecast period, however, is only slightly better than a historical average.

Further work could use a GARCH or HAR-RV model to estimate expected physical variance instead of relying on a trailing window. Extending the sample and testing whether the forecasting improvement is statistically significant would also help determine how useful the signal is.

## References and data

- Black, F., & Scholes, M. (1973). The Pricing of Options and Corporate Liabilities. *Journal of Political Economy*, 81(3), 637–654. https://doi.org/10.1086/260062
- Bollerslev, T., Tauchen, G., & Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies*, 22(11), 4463–4492. https://doi.org/10.1093/rfs/hhp008
- Cboe Global Markets. VIX Index historical data. https://www.cboe.com/tradable_products/vix/vix_historical_data/
- SPX price archive: https://github.com/vijinho/sp500/tree/5cba04e51bf6657440cdcd8c9a841fdcf4c21da9
- VIX data mirror: https://github.com/datasets/finance-vix/tree/bf4b77702f5981bc2896df8153de4a650a779db1

*Author note: This working paper has not been peer reviewed. The December 2026 revision used AI assistance for research design, programming, calculations and drafting.*
