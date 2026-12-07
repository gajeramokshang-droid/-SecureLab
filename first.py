# "I built a Python web scraper that collects product data from multiple"
# " demo e-commerce websites, validates domains and IP addresses for security,"
# " extracts product details using BeautifulSoup, and generates CSV and Markdown "
# "comparison reports."

import csv
import ipaddress
import re
import socket # converting a website name into an IP address.
import ssl # SSL (Secure Sockets Layer) is a security technology that protects data sent between your browser and a website.
from collections import defaultdict
from dataclasses import dataclass # it automatically generates init, repr, eq, and other methods for the class
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import urljoin, urlsplit # urljoin Used to combine a base URL and a relative URL into a complete URL. #split:Used to break a URL into parts.
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup


@dataclass(frozen=True) # frozen=True makes the instances of the class immutable, meaning that their attributes cannot be changed after they are created
class Product:
    source: str # store name
    name: str # product name
    price: str # raw price string as scraped from the website
    amount: Decimal # numeric price value for comparison
    currency: str # currency code (e.g., USD, EUR, GBP)
    rating: str # rating as scraped from the website (e.g., "4/5", "Not listed")
    availability: str # availability information
    url: str # product URL


SOURCES = (
    (
        "Books to Scrape",
        "https://books.toscrape.com/catalogue/page-1.html",
        "books",
    ),
    (
        "WebScraper.io Demo Store",
        "https://webscraper.io/test-sites/e-commerce/static/computers/laptops",
        "webscraper",
    ),
)
ALLOWED_HOSTS = {urlsplit(source[1]).hostname for source in SOURCES}
OUTPUT_CSV = Path(__file__).with_name("product_comparison.csv")
OUTPUT_REPORT = Path(__file__).with_name("comparison_report.md")


def validate_public_host(host: str) -> None:
    if host not in ALLOWED_HOSTS:
        raise ValueError(f"Host is not an approved demo store: {host}")

    addresses = {
        result[4][0].split("%", 1)[0]
        for result in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    }
    if not addresses:
        raise OSError(f"No IP addresses resolved for {host}")

    for address in addresses:
        if not ipaddress.ip_address(address).is_global:
            raise ValueError(f"Refusing non-public address {address} for {host}")


def fetch_page(url: str) -> BeautifulSoup:
    parsed_url = urlsplit(url)
    if parsed_url.scheme != "https" or not parsed_url.hostname:
        raise ValueError(f"Only HTTPS source URLs are allowed: {url}")
    validate_public_host(parsed_url.hostname)

    request = Request(
        url,
        headers={"User-Agent": "ProductComparisonDemo/1.0 (polite public-page fetch)"},
    )
    context = ssl.create_default_context()
    with urlopen(request, timeout=20, context=context) as response:
        if response.status != 200:
            raise OSError(f"Unexpected HTTP status {response.status} for {url}")
        return BeautifulSoup(response.read(), "html.parser")


def price_details(raw_price: str, currency_hint: str = "") -> tuple[Decimal, str]:
    match = re.search(r"\d[\d,]*(?:\.\d{1,2})?", raw_price)
    if not match:
        raise ValueError(f"Could not parse product price: {raw_price!r}")

    amount = Decimal(match.group().replace(",", ""))
    if currency_hint:
        currency = currency_hint
    elif "£" in raw_price:
        currency = "GBP"
    elif "€" in raw_price:
        currency = "EUR"
    elif "$" in raw_price:
        currency = "USD"
    else:
        currency = "Unknown"
    return amount, currency


def parse_books(soup: BeautifulSoup, source: str, base_url: str) -> list[Product]:
    products = []
    rating_names = {
        "One": "1/5",
        "Two": "2/5",
        "Three": "3/5",
        "Four": "4/5",
        "Five": "5/5",
    }
    for card in soup.select(".product_pod"):
        link = card.select_one("h3 a")
        price_tag = card.select_one(".price_color")
        if link is None or price_tag is None:
            continue

        raw_price = price_tag.get_text(strip=True)
        amount, currency = price_details(raw_price)
        rating_tag = card.select_one(".star-rating")
        rating_classes = rating_tag.get("class", []) if rating_tag else []
        rating_class = next(
            (name for name in rating_classes if name in rating_names), None
        )
        availability = card.select_one(".availability")
        products.append(
            Product(
                source=source,
                name=link.get("title") or link.get_text(" ", strip=True),
                price=raw_price,
                amount=amount,
                currency=currency,
                rating=rating_names.get(rating_class, "Not listed"),
                availability=(
                    availability.get_text(" ", strip=True)
                    if availability
                    else "Not listed"
                ),
                url=urljoin(base_url, link.get("href", "")),
            )
        )
    return products


def parse_webscraper(
    soup: BeautifulSoup, source: str, base_url: str
) -> list[Product]:
    products = []
    for card in soup.select(".thumbnail"):
        link = card.select_one("a.title")
        price_tag = card.select_one('[itemprop="price"]')
        if link is None or price_tag is None:
            continue

        raw_price = price_tag.get_text(strip=True)
        currency_tag = card.select_one('[itemprop="priceCurrency"]')
        currency_hint = currency_tag.get("content", "") if currency_tag else ""
        amount, currency = price_details(raw_price, currency_hint)
        rating_tag = card.select_one(".ratings [data-rating]")
        rating = (
            f'{rating_tag.get("data-rating")}/5'
            if rating_tag
            else "Not listed"
        )
        availability_tag = card.select_one(".availability")
        products.append(
            Product(
                source=source,
                name=link.get("title") or link.get_text(" ", strip=True),
                price=raw_price,
                amount=amount,
                currency=currency,
                rating=rating,
                availability=(
                    availability_tag.get_text(" ", strip=True)
                    if availability_tag
                    else "Not listed"
                ),
                url=urljoin(base_url, link.get("href", "")),
            )
        )
    return products


def scrape_products() -> list[Product]:
    products = []
    for source, url, parser_name in SOURCES:
        soup = fetch_page(url)
        if parser_name == "books":
            products.extend(parse_books(soup, source, url))
        else:
            products.extend(parse_webscraper(soup, source, url))
    if not products:
        raise RuntimeError("The configured demo stores returned no products")
    return products


def write_csv(products: list[Product]) -> None:
    with OUTPUT_CSV.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=(
                "Source",
                "Product Name",
                "Price",
                "Currency",
                "Rating",
                "Availability",
                "Product URL",
                "Scraped At (UTC)",
            ),
        )
        writer.writeheader()
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for product in products:
            writer.writerow(
                {
                    "Source": product.source,
                    "Product Name": product.name,
                    "Price": product.price,
                    "Currency": product.currency,
                    "Rating": product.rating,
                    "Availability": product.availability,
                    "Product URL": product.url,
                    "Scraped At (UTC)": timestamp,
                }
            )


def build_report(products: list[Product]) -> str:
    grouped = defaultdict(list)
    for product in products:
        grouped[product.source].append(product)

    lines = [
        "# Product comparison report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
        "These are scraping-demo stores with different product catalogs, not matched "
        "SKUs. Prices are compared only within the same currency. “Not listed” means "
        "the source page did not provide that field.",
        "",
        "## Store summary",
        "",
        "| Store | Products | Price range summary | Ratings listed | Availability listed |",
        "|---|---:|---|---:|---:|",
    ]

    for source, source_products in grouped.items():
        by_currency = defaultdict(list)
        for product in source_products:
            by_currency[product.currency].append(product)
        price_summary = []
        for currency, currency_products in sorted(by_currency.items()):
            cheapest = min(currency_products, key=lambda product: product.amount)
            average = sum(
                (product.amount for product in currency_products), Decimal("0")
            ) / len(currency_products)
            price_summary.append(
                f"{currency}: avg {average:.2f}, lowest {cheapest.price} "
                f"({cheapest.name})"
            )
        ratings_listed = sum(
            product.rating != "Not listed" for product in source_products
        )
        availability_listed = sum(
            product.availability != "Not listed" for product in source_products
        )
        lines.append(
            f"| {source} | {len(source_products)} | {'; '.join(price_summary)} "
            f"| {ratings_listed}/{len(source_products)} "
            f"| {availability_listed}/{len(source_products)} |"
        )

    lines.extend(
        [
            "",
            "## Product listings",
            "",
            "| Store | Product | Price | Rating | Availability |",
            "|---|---|---:|---:|---|",
        ]
    )
    for product in products:
        lines.append(
            f"| {product.source} | {product.name} | {product.price} "
            f"| {product.rating} | {product.availability} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    products = scrape_products()
    write_csv(products)
    OUTPUT_REPORT.write_text(build_report(products), encoding="utf-8")
    print(f"Scraped {len(products)} products from {len(SOURCES)} demo stores.")
    print(f"CSV: {OUTPUT_CSV}")
    print(f"Report: {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
