import random
from datetime import datetime, timedelta, timezone

from app.database import get_connection

NUM_PRODUCTS = 20   # simulate history for the first 20 products
NUM_DAYS = 90
SEED = 42


def simulate_history() -> None:
    """Replace price history of the first products with fake data."""
    random.seed(SEED)
    today = datetime.now(timezone.utc).replace(hour=3, minute=0, second=0, microsecond=0)

    with get_connection() as conn:
        products = conn.execute(
            "SELECT id, (SELECT price FROM prices WHERE product_id = products.id "
            "ORDER BY scraped_at DESC LIMIT 1) FROM products ORDER BY id LIMIT ?",
            (NUM_PRODUCTS,),
        ).fetchall()

        for product_id, base_price in products:
            # remove the old real rows of this product, then add fake ones
            conn.execute("DELETE FROM prices WHERE product_id = ?", (product_id,))

            trend = random.uniform(-0.05, 0.08)   # price change per day
            price = base_price

            for day in range(NUM_DAYS, 0, -1):
                price = max(1.0, price + trend + random.gauss(0, 0.4))
                scraped_at = (today - timedelta(days=day)).isoformat()
                conn.execute(
                    "INSERT INTO prices (product_id, price, scraped_at) VALUES (?, ?, ?)",
                    (product_id, round(price, 2), scraped_at),
                )

    print(f"Simulated {NUM_DAYS} days of prices for {len(products)} products")


if __name__ == "__main__":
    simulate_history()