import numpy as np
from datetime import datetime
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

from app.database import get_connection

TEST_RATIO = 0.2


def load_history(product_id: int) -> tuple[np.ndarray, np.ndarray]:
    """Return (days, prices) for one product. days = 0, 1, 2, ..."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT scraped_at, price FROM prices "
            "WHERE product_id = ? ORDER BY scraped_at",
            (product_id,),
        ).fetchall()

    first = datetime.fromisoformat(rows[0][0])
    days = np.array(
        [(datetime.fromisoformat(r[0]) - first).days for r in rows]
    ).reshape(-1, 1)          # scikit-learn wants a 2D array
    prices = np.array([r[1] for r in rows])
    return days, prices


def train_one(product_id: int) -> None:
    days, prices = load_history(product_id)

    split = int(len(days) * (1 - TEST_RATIO))
    x_train, x_test = days[:split], days[split:]
    y_train, y_test = prices[:split], prices[split:]

    model = LinearRegression()
    model.fit(x_train, y_train)

    mae = mean_absolute_error(y_test, model.predict(x_test))

    print(f"Product {product_id}: {len(days)} records "
          f"({len(x_train)} train, {len(x_test)} test)")
    print(f"slope = {model.coef_[0]:.4f} per day, intercept = {model.intercept_:.2f}")
    print(f"MAE on test data = {mae:.2f}")
    print(f"Prediction for day {days[-1][0] + 7}: "
          f"{model.predict([[days[-1][0] + 7]])[0]:.2f}")


if __name__ == "__main__":
    train_one(5)