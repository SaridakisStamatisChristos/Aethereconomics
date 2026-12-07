# Empirical conventions

CSV import requires explicit column types, decimal separator, date format, missing tokens and optional single-series time column. Missing data are represented by null, never automatically filled. Date keys must be unique and chronological, and joins reject duplicate keys and ambiguous overlapping names. Transformations preserve parent content hashes and provenance.

OLS/WLS use a whitened least-squares design; WLS analytic weights represent inverse relative error variance. Rank and conditioning are checked before fitting. HC3 is computed from the whitened QR factors; at unit leverage it is undefined. Intervals use residual-degree-of-freedom Student t critical values as a convention, not a universal finite-sample guarantee for robust covariance. Influence uses whitened leverage and residuals. Complete-case deletion is explicit and may bias inference.

Price indices use a fixed declared base and common basket definitions. Laspeyres is not an official CPI. Paasche/Fisher are undefined for a zero current basket. Real conversion requires a compatible deflator normalized to 100. Gini is population-weighted for nonnegative incomes, zero observation weights excluded, no bias correction; zero aggregate income is undefined.

Forecasts use only observations before each origin. Naive uses last value, seasonal naive repeats last cycle, AR fits intercept and lag coefficients by least squares. No automatic imputation, model substitution or future-dependent preprocessing. Scores share common origin/timestamp cells; failed folds remain visible. Conditional Gaussian AR intervals omit parameter uncertainty and are not calibrated empirical coverage claims.

DiD compares four cell means and reports the ATT only under stated identifying assumptions. It does not infer a valid causal design from data. No standard errors are supplied for DiD without a defensible assignment/sampling structure. Randomized means offers a conservative Neyman variance estimate only for declared complete randomization, unique unit IDs and adequate arm sizes.
