import wifi
import urequests
import secrets
import time

def extract_quotes(data):
    quotes = []

    for stock in data.get("body", []):
        quote = {
            "symbol": stock.get("symbol"),
            "name": stock.get("shortName"),
            "price": stock.get("regularMarketPrice"),
            "change": stock.get("regularMarketChange"),
            "change_percent": stock.get("regularMarketChangePercent"),
            "currency": stock.get("currency"),
            "market_state": stock.get("marketState")
        }

        quotes.append(quote)

    return quotes

# Connect to Wi-Fi
if not wifi.connect():
    print("Wi-Fi connection failed")
    raise RuntimeError("No Wi-Fi connection")

# Yahoo Finance API
url = "https://yahoo-finance15.p.rapidapi.com/api/v1/markets/stock/quotes"

headers = {
    "x-rapidapi-key": secrets.RAPIDAPI_KEY,
    "x-rapidapi-host": secrets.RAPIDAPI_HOST
}

params = "?ticker=BRK-B,NTDOY,NKE"

print("Requesting BRK-B quote...")

try:
    response = urequests.get(
        url + params,
        headers=headers
    )

    print("HTTP Status:", response.status_code)
    print("Response:")
    print(response.text)
    
    data = response.json()
    quotes = extract_quotes(data)

    print("Simplified stock data:")

    for quote in quotes:
        print(quote)
    
    print("Response keys:", data.keys())
    print("Body length:", len(data.get("body", [])))

    if data.get("body"):
        print("Quote fields:")
        print(data["body"][0].keys())
    
    response.close()

except Exception as e:
    print("API request failed:", e)

#depricated code
'''
import wifi
import secrets

print("Connecting to Wi-Fi...")

if not wifi.connect():
    print("Wi-Fi connection failed")
else:
    print("Wi-Fi connected!")
    print("Ready to test Yahoo Finance.")
# Check HTTP Library functionality.
print("Checking HTTP library...")

try:
    import urequests
    print("urequests is available!")
except ImportError:
    print("urequests is not installed.")

try:
    import requests
    print("requests is available!")
except ImportError:
    print("requests is not installed.")
'''

