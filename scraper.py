import json
import re
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-IN,en;q=0.9",
}

def _extract_from_jsonld(soup):
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
        except Exception:
            continue

        items = data if isinstance(data, list) else [data]
        for item in items:
            if not isinstance(item, dict):
                continue
            offers = item.get("offers")
            if isinstance(offers, list) and offers:
                offers = offers[0]
            if isinstance(offers, dict) and offers.get("price") is not None:
                currency = offers.get("priceCurrency", "")
                price = f"{currency} {offers['price']}".strip()
                title = item.get("name")
                return title, price
    return None, None

def fetch_product(url: str):
    res = requests.get(url, headers=HEADERS, timeout=15)
    res.raise_for_status()
    res.encoding = res.apparent_encoding or "utf-8"
    soup = BeautifulSoup(res.text, "html.parser")

    # 1. Try standard e-commerce metadata (works on most Shopify / D2C stores)
    title, price = _extract_from_jsonld(soup)

    # 2. Fallback title
    if not title:
        h1 = soup.find("h1")
        title = h1.get_text(strip=True) if h1 else (soup.title.get_text(strip=True) if soup.title else "Unknown Product")

    # 3. Fallback price (OpenGraph meta tag, then old demo selector, then regex)
    if not price:
        meta_price = soup.find("meta", property="product:price:amount") or soup.find("meta", property="og:price:amount")
        if meta_price and meta_price.get("content"):
            meta_curr = soup.find("meta", property="product:price:currency") or soup.find("meta", property="og:price:currency")
            curr = meta_curr["content"] if meta_curr and meta_curr.get("content") else ""
            price = f"{curr} {meta_price['content']}".strip()

    if not price:
        demo_el = soup.select_one("p.price_color")
        if demo_el:
            price = demo_el.get_text(strip=True)

    if not price:
        text = soup.get_text(" ", strip=True)
        match = re.search(r"(?:₹|Rs\.?|INR|\$|£|€)\s?\d[\d,]*(?:\.\d{1,2})?", text)
        price = match.group(0) if match else "Price not found"

    return title, price