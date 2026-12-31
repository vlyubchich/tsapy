# Time Series Analysis in Python

This repository builds a Python Quarto book. Chapters are written in `.qmd` with Python code chunks executed by the Jupyter engine.

## Environment

Create a Python virtual environment and install required packages:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Core packages:
- Data & math: numpy, pandas, scipy
- Modeling: statsmodels (OLS, time series, diagnostics), pmdarima (auto-ARIMA), pygam (GAMs), arch (GARCH), linearmodels (panel), pingouin (Q–Q plots with confidence bands), patsy (formula splines)
- I/O: pyreadr (load .RData if needed), yfinance (download financial data)
- Viz: matplotlib, seaborn

## Build the book

Render the entire book:

```powershell
quarto render
```

To render a single chapter while iterating:

```powershell
quarto render l01_regression.qmd
```

Output is written to `_site/` as configured in `_quarto.yml` (not committed).

## Publishing (GitHub Pages)

Compiled output is not committed. `.github/workflows/publish.yml` renders the book on every push to `main` and deploys it to GitHub Pages.

One-time setup on GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

The site is then available at `https://vlyubchich.github.io/tsapy/`.

## Authoring conventions (R → Python)

- Data loading:
  - `read.delim("data/dish.txt")` → `pandas.read_csv("data/dish.txt", sep="\t")`
  - For `.RData`, prefer `pyreadr.read_r()` or pre-convert to CSV/Parquet once and commit to `data/`.
  - Every dataset used in a chapter is stored in `data/` and read locally, so chapters render offline. Datasets from R packages (`datasets`, `MASS`, `Ecdat`, ...) are fetched once with `sm.datasets.get_rdataset(name, package).data` and saved as CSV with a `date` (or `year`) column; read them with `pd.read_csv("data/accdeaths.csv", parse_dates=["date"], index_col="date")`.
- Modeling:
  - `lm(y ~ x1 + x2, data=...)` → `statsmodels.formula.api.ols("y ~ x1 + x2", data=...).fit()`
  - Durbin–Watson: `statsmodels.stats.stattools.durbin_watson(resid)`
  - Runs test: `statsmodels.sandbox.stats.runs.runstest_1samp(resid, cutoff="median", correction=False)` (median cutoff matches R's `lawstat`/`randtests`)
  - ARIMA/SARIMAX: `statsmodels.tsa.arima.model.ARIMA` or `pmdarima.auto_arima` (in place of `fable::ARIMA()`/`forecast::auto.arima()`); residual diagnostics with the results method `plot_diagnostics()`
  - Seasonal ARIMA: `ARIMA(y, order = (p, d, q), seasonal_order = (P, D, Q, s))`; for `pmdarima.auto_arima(y, seasonal = True, m = s)`, pass `d` and `D` identified by the Box–Jenkins analysis when the default unit-root tests disagree with `forecast::auto.arima()`. With differencing, the first `d + s*D` residuals are initialization artifacts (e.g., `resid.iloc[0]` equals the first observation); drop them before custom residual plots
  - AR order selection: `statsmodels.tsa.ar_model.ar_select_order(y, maxlag, ic = "aic")` (in place of `ar()`); Yule–Walker estimates with `statsmodels.regression.linear_model.yule_walker`
  - Simulating ARMA processes: `ArmaProcess.from_coeffs(arcoefs, macoefs).generate_sample(nsample, burnin)` (in place of `arima.sim()`); theoretical ACF/PACF with the `ArmaProcess` methods `acf()`/`pacf()` (in place of `ARMAacf()`)
  - Annual series for modeling: use a `PeriodIndex` (e.g., `pd.PeriodIndex(df["Year"].astype(str), freq = "Y")`) so `statsmodels` can produce dated forecasts
  - Smoothing: `rolling(window, center=True).mean()` (moving average), `statsmodels.nonparametric.smoothers_lowess.lowess`, `statsmodels.tsa.seasonal.seasonal_decompose`/`STL`, `statsmodels.tsa.holtwinters.ExponentialSmoothing`
  - GAMs: `pygam.LinearGAM`/`pygam.GAM` with `gridsearch()` for smoothing parameter selection (in place of `mgcv::gam`)
  - GARCH: `arch.arch_model(100 * returns, vol = "GARCH", p = 1, q = 1, dist = "t")` (in place of `fGarch::garchFit()`); fit returns in percent because the optimizer is unstable for small-scale data (this rescales `mu` by 100 and `omega` by 100²); standardized residuals with the results attribute `std_resid`; Engle's ARCH LM test with `statsmodels.stats.diagnostic.het_arch` (in place of `FinTS::ArchTest()`)
  - Trend tests: Mann–Kendall via `scipy.stats.kendalltau(t, x)` (in place of `Kendall::MannKendall()`; no continuity correction, so p-values differ slightly); sieve-bootstrapped t, Mann–Kendall, and WAVK tests and the hybrid-bootstrap WAVK test are implemented in `l07_trendtest.qmd` (in place of `funtimes::notrend_test()`/`wavk_test()`), with AR order by standard BIC (`ar_select_order`) and Yule–Walker coefficients
  - Unit roots: `statsmodels.tsa.stattools.adfuller(x, regression = "c", autolag = "AIC")` (in place of `tseries::adf.test()`/`urca::ur.df()`); `regression` sets the deterministic terms (`"n"`, `"c"`, `"ct"`, `"ctt"`), and `regresults = True` returns the test regression
  - Cointegration: Engle–Granger residuals from `smf.ols()` tested with `adfuller(x, maxlag = int((n - 1) ** (1 / 3)), regression = "ct", autolag = None)` (matches `tseries::adf.test()`); error correction models with `smf.ols()` and lags created by `pandas` `shift()` (in place of `dynlm`); Johansen test with `statsmodels.tsa.vector_ar.vecm.coint_johansen(data, det_order = 0, k_ar_diff = 1)` (in place of `urca::ca.jo()`), reporting both trace (`lr1`, `cvt`) and maximal eigenvalue (`lr2`, `cvm`) statistics
  - Correlation test: `scipy.stats.pearsonr(x, y)` with the result method `confidence_interval()` (in place of `cor.test()`)
  - ACF/PACF: `plot_acf(x, zero=False, bartlett_confint=False)` (constant ±1.96/√n bounds like `forecast::ggAcf()`) and `plot_pacf(x, zero=False)`
  - Ljung–Box: `statsmodels.stats.diagnostic.acorr_ljungbox`
  - Cross-correlation: `cross_corr()`/`plot_ccf()` helpers in `l09_tsreg2.qmd` built on `statsmodels.tsa.stattools.ccf` (negative lags from `ccf(y, x)`; R's sign convention and default `lag.max`); sieve-bootstrapped CCF bands (in place of `funtimes::ccf_boot()`) use the L07 sieve bootstrap
  - Regression with ARMA errors: `pmdarima.auto_arima(y, X = df[["x"]])` (use `X`; the old `exogenous` argument is silently ignored); the reported `intercept` is the ARMA constant c, so the regression intercept is c/(1 − φ1 − … − φp)
  - GAMLSS: negative binomial (NBI) regression for both mean and dispersion via a custom `statsmodels.base.model.GenericLikelihoodModel` with patsy `bs(x, df = 4)` smooths (in place of `gamlss::gamlss()` with `pb()`), diagnosed with randomized quantile residuals
  - Causality: `statsmodels.tsa.stattools.grangercausalitytests(data[["y", "x"]], maxlag = [1])` (in place of `lmtest::grangertest()`); equivalent nested-model F-tests with `statsmodels.stats.anova.anova_lm(restricted, full)`
  - Panel: `linearmodels.panel.PanelOLS`
- Normality checks:
  - Shapiro–Wilk: `scipy.stats.shapiro(x)`
  - Q–Q plots: `pingouin.qqplot(x, confidence=0.95)` (with a confidence envelope, like `ggpubr::ggqqplot()`) or `statsmodels.api.qqplot(x, line="q")`
- Visualization:
  - Use seaborn/matplotlib (`sns.set_theme(style="whitegrid")`) and a consistent figure size (8x5 in; 10x4 for two-panel figures labeled A, B).
  - Use lowercase chunk labels (e.g., `fig-birthsacf`); labels with uppercase letters do not resolve as cross-references with the Jupyter engine.
- Math:
  - In multi-line display equations (`split`, `align`, `array`, `cases`, matrices), end rows with a double backslash `\\`. A single `\` (e.g., left after automated edits) is not a line break, so all rows render on one line.
- Reproducibility:
  - Use `numpy.random.seed(seed)` in stochastic examples.

## Current status

- The project is configured to run with the Jupyter engine (`_quarto.yml`).
- Reviewed and published (listed in `_quarto.yml`): `l01_regression.qmd`, `l02_tsintro.qmd`, `l03_smoothing.qmd`, `l04_arma.qmd`, `l05_arima.qmd`, `l06_garch.qmd`, `l07_trendtest.qmd`, `l08_tsreg1.qmd`, `l09_tsreg2.qmd`, appendices `s1_wls.qmd` and `s2_gls.qmd`.
- Translated, pending review (commented out in `_quarto.yml`): `l12_forecast.qmd` (the slow insurance cross-validation loop is shown with `eval: false`; its results are precomputed in `data/insurance_forecast_cv.npz`).
- Drafted in Python, pending review (commented out in `_quarto.yml`): `l13`.
- Not started (R placeholders only): `l10_causality.qmd`, `l11_panel.qmd`.
- Chapters are translated in-place (keeping filenames) and uncommented in `_quarto.yml` once reviewed.
