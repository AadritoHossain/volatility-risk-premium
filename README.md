# Implied and Realized Variance | SPX & SPY

Independent quantitative finance research by Aadrito Hossain, MSE Financial Mathematics student at Johns Hopkins University. December 2026 research revision.

[Research paper](report/research_paper.md) · [Website](https://aadritohossain.com) · [Reference results](results/reference_summary.json)

## Research questions

1. Does VIX-implied annualized variance exceed the next 21 trading sessions' realized variance?
2. Does a point-in-time signal (implied variance minus trailing realized variance) predict subsequent index returns beyond a historical mean?

A separate SPY option-pricing case study reproduces the original 11.09% ATM implied volatility; the historical study uses SPX price-index returns and VIX, not a fabricated historical SPY option chain.

## Historical findings (fixed archive, 2004–2018)

| Metric | Result |
|---|---:|
| Month-ends | 178 |
| Positive ex-post variance gaps | 81.46% |
| Mean variance gap | 0.006305 (95% HAC CI includes zero) |
| In-sample R² | 16.73% |
| Expanding-window out-of-sample R² | 0.91% |

The in-sample relationship is much stronger than the out-of-sample evidence. This is an exploratory working paper, not a validated trading strategy or peer-reviewed publication.

## Reproduce

Use Python 3.11–3.13 in a fresh virtual environment. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-research.txt
python -m unittest discover -s tests -v
python -m src.historical_study
```

The command downloads two **commit-pinned** source CSVs (internet required), validates inputs and writes the derived panel, forecasts, summary and figure to results/reproduction/. If downloads are unavailable, save the pinned source files locally and pass --spx path/to/sp500.csv --vix path/to/vix-daily.csv. See [source and methods](report/research_paper.md). Compare with results/reference_summary.json; the reference calculation was performed separately on the source data, not by executing the full Python pipeline in this environment. The fixed end date is December 21, 2018; no current results are asserted.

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
| report/final_report.pdf | Original report, retained for provenance; superseded by working paper |

## Research integrity

No historical option chains are fabricated from live Yahoo Finance calls. The ex-post gap is distinct from a signal known at forecast time, and the historical sample does not establish causal effects or profitable trading. The original report and notebook are retained for transparency, including original limitations and scratch cells. AI assistance was used for the original project and substantially for this revision (design, code, calculations and writing). Review and reproduce before claiming independent authorship of the new results.
