# Price Tracker

A small learning project that scrapes book prices from [books.toscrape.com](https://books.toscrape.com/), stores them in SQLite, shows price history on a web dashboard, and predicts the price trend with scikit-learn.

![Dashboard with price history and prediction](docs/dashboard.png)

## Features

- Scrapes all listing pages with a delay between requests and a clear User-Agent
- Stores every run as a new price record in SQLite
- Runs the scraper daily at 03:00 with APScheduler
- Dashboard with product search and price charts (FastAPI + Chart.js)
- 7-day price prediction with Linear Regression

## Getting started

Requires Python 3.12+. Run all commands from the project root.

### 1. Install

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

### 2. Collect data

```bash
python -m app.main_scrape     # takes a few minutes because of the delays
```

### 3. Simulate history and train the models

A single scrape is not enough history for a model, so this step creates 90 days of fake prices.

> **Warning:** `simulate` deletes the existing price rows of the first 20 products.

```bash
python -m app.simulate
python -m app.ml
```

### 4. Start the dashboard

```bash
uvicorn app.api:app --reload
```

Open http://127.0.0.1:8000 (API docs: http://127.0.0.1:8000/docs).

### 5. Daily scraping (optional)

```bash
python -m app.scheduler
```
## How it works

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant SC as Scraper
    participant W as books.toscrape.com
    participant DB as SQLite
    participant API as FastAPI
    participant B as Browser

    Note over S,DB: Daily scrape (03:00)
    S->>SC: run_scrape_job()
    loop every listing page
        SC->>W: GET page (User-Agent)
        W-->>SC: HTML
        Note over SC: parse products, wait 3s
    end
    SC->>DB: save_products()

    Note over DB,B: Viewing price history
    B->>API: GET /products/{id}/prices
    API->>DB: SELECT price history
    DB-->>API: rows
    Note over API: predict 7 days with model.pkl
    API-->>B: history + predictions
    Note over B: draw chart (Chart.js)
```
## Architecture

![Architecture sketch](docs/architecture.png)
## Database

![ER diagram](docs/database-erd.png)

Each scrape adds a new row to `prices`, so the history of every product is kept.

## Price prediction

Each product has its own `LinearRegression` model: `price = slope × day + intercept`.

- The data is split by time (first 80% for training, last 20% for testing), without shuffling.
- The average test MAE across 20 products is **1.83** (£), on simulated data.
- After the evaluation, the final model is retrained on all records and saved to `data/model.pkl`.
- The API loads this file and predicts the next 7 days.

Single-product training and evaluation:

![train_one function](docs/carbon-train-one.png)

Serving predictions in the API:

![predict_prices and get_price_history](docs/carbon-price-history.png)

## Limitations

- Price history is simulated, so predictions only show that the pipeline works.
- A linear model only follows the overall trend.
- Models are not retrained automatically. Run `python -m app.ml` after collecting new data.
- The scheduler needs a machine that is always on (a server for real use).

## Security

Only load `model.pkl` files you created yourself: loading a pickle file can execute arbitrary code.

## Responsible scraping

Check `robots.txt` and the site's terms before scraping a new site. Use delays between requests and a clear User-Agent.