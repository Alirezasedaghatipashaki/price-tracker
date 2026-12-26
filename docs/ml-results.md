# ML results (LinearRegression, 80/20 time-based split)

Data: simulated 90 days of prices (SEED = 42)

| Product | Records | Train | Test | Slope (per day) | Intercept | MAE (test) | Prediction (day 96) |
|---|---|---|---|---|---|---|---|
| 1 | 90 | 72 | 18 | 0.0004 | 53.27 | 1.39 | 53.30 |
| 2 | 90 | 72 | 18 | 0.0959 | 54.21 | 1.63 | 63.41 |
| 5 | 90 | 72 | 18 | -0.0413 | 53.62 | 1.20 | 49.66 |

Note: the data is simulated, so these numbers only show that the pipeline works.