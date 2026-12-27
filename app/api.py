from datetime import datetime, timedelta
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import get_connection

app = FastAPI(title="Price Tracker API")
MODEL_PATH = Path("data/model.pkl")
FORECAST_DAYS = 7


def predict_prices(product_id: int, last_scraped_at: str) -> list[dict]:
    """Predict prices for the days after the last record."""
    if not MODEL_PATH.exists():
        return []

    entry = joblib.load(MODEL_PATH).get(product_id)
    if entry is None:
        return []

    first = datetime.fromisoformat(entry["first_date"])
    last = datetime.fromisoformat(last_scraped_at)
    dates = [last + timedelta(days=i) for i in range(1, FORECAST_DAYS + 1)]
    days = [[(d - first).days] for d in dates]
    prices = entry["model"].predict(days)

    return [
        {"date": d.isoformat(), "price": round(float(p), 2)}
        for d, p in zip(dates, prices)
    ]


@app.get("/products")
def list_products(limit: int = Query(20, ge=1, le=100), search: str | None = None) -> list[dict]:
    """Return products with their latest price."""
    query = """
        SELECT p.id, p.name, p.url,
               (SELECT price FROM prices
                WHERE product_id = p.id
                ORDER BY scraped_at DESC LIMIT 1) AS latest_price
        FROM products p
    """
    params: list = []
    if search:
        query += " WHERE p.name LIKE ?"
        params.append(f"%{search}%")
    query += " ORDER BY p.id LIMIT ?"
    params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [
        {"id": r[0], "name": r[1], "url": r[2], "latest_price": r[3]}
        for r in rows
    ]


@app.get("/products/{product_id}/prices")
def get_price_history(product_id: int) -> dict:
    """Return the price history of one product."""
    with get_connection() as conn:
        product = conn.execute(
            "SELECT id, name FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")
        rows = conn.execute(
            "SELECT price, scraped_at FROM prices "
            "WHERE product_id = ? ORDER BY scraped_at",
            (product_id,),
        ).fetchall()
    return {
        "id": product[0],
        "name": product[1],
        "history": [{"price": r[0], "scraped_at": r[1]} for r in rows],
        "predictions": predict_prices(product_id, rows[-1][1]) if rows else [],
    }


BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Serve the dashboard page."""
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")