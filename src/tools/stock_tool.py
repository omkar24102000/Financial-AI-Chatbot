
import os
import requests
from dotenv import load_dotenv
from pathlib import Path
from langchain_core.tools import tool

from src.core.config import TWELVE_DATA_API_KEY

# BASE_DIR = Path(__file__).resolve().parents[2]
# load_dotenv(BASE_DIR / ".env")

API_KEY =TWELVE_DATA_API_KEY

print("API key loaded:", bool(API_KEY))
API_URL = "https://api.twelvedata.com/quote"

@tool
def get_stock_price(symbol: str, market: str, exchange: str = "") -> str:
    """
    Get the latest available stock quote.

    Args:
        symbol: Stock ticker, e.g. AAPL or RELIANCE.
        market: Either India or US.
        exchange: NSE, BSE, NASDAQ, NYSE, or empty.
    """

    if not API_KEY:
        return "Error: Twelve Data API key is not configured."

    market = market.strip().lower()

    if market not in ("india", "us"):
        return "Error: Market must be India or US."

    if market == "india" and not exchange:
        exchange = "NSE"

    params = {
        "symbol": symbol,
        "apikey": API_KEY,
    }

    if exchange:
        params["exchange"] = exchange.upper()

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        if "code" in data or data.get("status") == "error":
            return f"API error: {data.get('message', data)}"

        result = {
            "company": data.get("name"),
            "symbol": data.get("symbol"),
            "exchange": data.get("exchange"),
            "currency": data.get("currency"),
            "latest_price": data.get("close"),
            "previous_close": data.get("previous_close"),
            "change": data.get("change"),
            "percent_change": data.get("percent_change"),
            "quote_date": data.get("datetime"),
            "last_quote_at": data.get("last_quote_at"),
            "market_open": data.get("is_market_open"),
            "source": "Twelve Data"
        }

        return str(result)

    except requests.RequestException as error:
        return f"Stock API request failed: {error}"


@tool
def convert_usd_to_inr(amount: float, date: str = "") -> str:
    """
    Convert a USD amount to INR.

    Args:
        amount: Amount in US dollars.
        date: Optional YYYY-MM-DD, such as the buy date. Empty means latest rate.
    """
    params = {"symbol": "USD/INR", "apikey": API_KEY}
    if date:
        params["date"] = date

    try:
        data = requests.get(
            "https://api.twelvedata.com/exchange_rate",
            params=params, timeout=15
        ).json()
    except requests.RequestException as error:
        return f"Exchange rate request failed: {error}"

    if "rate" not in data:
        return f"API error: {data.get('message', data)}"

    rate = float(data["rate"])
    return (f"USD {amount:.2f} = INR {amount * rate:.2f} "
            f"(rate {rate}, requested date: {date or 'latest'})")