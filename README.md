# Implied and Realized Variance | SPX & SPY

Quantitative finance working paper by Aadrito Hossain, MSE Financial Mathematics student at Johns Hopkins University. Updated December 2026.

[Research paper](report/research_paper.md) · [Website](https://aadritohossain.com) · [Reference results](results/reference_summary.json)

## Research questions

1. Does VIX-implied annualized variance exceed the next 21 trading sessions' realized variance?
2. Does a point-in-time signal (implied variance minus trailing realized variance) predict subsequent index returns beyond a historical mean?

The project also includes a SPY option pricing example, which reproduces the 11.09% near-the-money implied volatility from the earlier notebook. The historical analysis uses SPX price-index returns and VIX.

## Historical findings (fixed archive, 2004–2018)

| Metric | Result |
|---|---:|
| Month-ends | 178 |
| Positive ex-post variance gaps | 81.46% |
| Mean variance gap | 0.006305 (95% HAC CI includes zero) |
| In-sample R² | 16.73% |
| Expanding-window out-of-sample R² | 0.91% |

The regression explains more variation in the full sample than it does in the later period. Forecast accuracy improves only slightly over the historical mean.

## Reproduce

Use Python 3.11–3.13 in a fresh virtual environment. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-research.txt
python -m unittest discover -s tests -v
python -m src.historical_study
```

The script reads two CSV files from fixed GitHub commits and writes the monthly dataset, forecasts, summary and figure to `results/reproduction/`. If needed, download the source files and pass `--spx path/to/sp500.csv --vix path/to/vix-daily.csv`. Compare the output with `results/reference_summary.json`. The reference values were computed separately from the source files; the full Python pipeline and tests still require independent execution. See the [paper](report/research_paper.md) for data sources and limitations.

## Files

| Path | Purpose |
|---|---|
| src/historical_study.py | Historical data, HAC regression, expanding forecasts |
| src/research_options.py | Dividend-aware European pricing and IV inversion with quote diagnostics |
| tests/test_research.py | Numerical and time-alignment tests |
| notebooks/research.ipynb | Clean research walkthrough |
| report/research_paper.md | Revised working paper, hypotheses, results, references |
| results/reference_summary.json | Independently calculated archival-data benchmark |
| notebooks/exploration.ipynb | Original exploratory notebook (archive; not Run All) |

