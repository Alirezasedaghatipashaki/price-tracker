
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"

HEADERS = {
    "User-Agent": "PriceTrackerLearningBot/1.0 (personal learning project)"
}

DELAY_SECONDS = 3


def fetch_page(url: str) -> str:
    """Download one page and return its HTML."""
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text


def parse_products(
    html: str,
    current_url: str = BASE_URL
) -> list[dict[str, str | float]]:
    """Extract name, price and link of every book on a listing page."""

    soup = BeautifulSoup(html, "html.parser")
    products: list[dict[str, str | float]] = []

    for article in soup.select("article.product_pod"):

        link = article.select_one("h3 a")

        if link is None:
            continue

        name = link.get("title")
        href = link.get("href")

        if not isinstance(name, str) or not isinstance(href, str):
            continue

        price_element = article.select_one("p.price_color")

        if price_element is None:
            continue

        price_text = price_element.get_text(strip=True)

        try:
            price = float(price_text.replace("£", ""))
        except ValueError:
            continue

        url = urljoin(current_url, href)

        products.append({
            "name": name,
            "price": price,
            "url": url
        })

    return products


def find_next_page(html: str, current_url: str) -> str | None:
    """Return the URL of the next listing page, or None on the last page."""

    soup = BeautifulSoup(html, "html.parser")
    next_link = soup.select_one("li.next a")

    if next_link is None:
        return None

    href = next_link.get("href")

    if not isinstance(href, str):
        return None

    return urljoin(current_url, href)


def scrape_all(
    start_url: str = BASE_URL,
    max_pages: int | None = None
) -> list[dict[str, str | float]]:
    """Walk through listing pages and collect all products."""

    all_products: list[dict[str, str | float]] = []

    url: str | None = start_url
    page_count = 0

    while url:

        print(f"Scraping: {url}")

        html = fetch_page(url)

        all_products.extend(parse_products(html, url))

        page_count += 1

        if max_pages is not None and page_count >= max_pages:
            break

        url = find_next_page(html, url)

        if url:
            time.sleep(DELAY_SECONDS)

    return all_products


if __name__ == "__main__":

    products = scrape_all()

    print(f"Found {len(products)} products")

    for product in products[:3]:
        print(product)
