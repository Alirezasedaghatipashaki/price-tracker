from app.scraper import scrape_all
from app.database import init_db, save_products


def run_scrape_job(max_pages: int | None = None) -> None:
    """Scrape all pages and save a new price row for each product."""
    init_db()
    products = scrape_all(max_pages=max_pages)
    saved = save_products(products)
    print(f"Saved {saved} price rows")


if __name__ == "__main__":
    run_scrape_job()