
import os
import time
import requests
from bs4 import BeautifulSoup

TOKEN = os.environ["RUBIKA_TOKEN"]
CHAT_ID = os.environ["RUBIKA_CHAT_ID"]

STOCK_URL = "https://fruityblox.com/stock"
API_URL = f"https://botapi.rubika.ir/v3/{TOKEN}/sendMessage"

HEADERS = {"User-Agent": "Mozilla/5.0"}

def get_stock():
    r = requests.get(STOCK_URL, headers=HEADERS, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    result = {}

    for heading in soup.find_all("h2"):
        name = heading.get_text(strip=True)

        if name not in ("Normal", "Mirage"):
            continue

        section = heading.find_parent("section")
        if not section:
            continue

        fruits = [
            h3.get_text(strip=True)
            for h3 in section.find_all("h3")
            if h3.get_text(strip=True)
        ]

        result[name] = fruits

    if not result.get("Normal") or not result.get("Mirage"):
        raise ValueError("Could not read stock")

    return result


def make_message(stock):
    normal = "\n".join(
        "│ 🍎 " + fruit for fruit in stock["Normal"]
    )
    mirage = "\n".join(
        "│ 🌌 " + fruit for fruit in stock["Mirage"]
    )

    return (
        "🎄📈 استاک بلاکس فروت\n"
        "❄️━━━━━━━━━━━━━━❄️\n"
        "🛒 استاک عادی\n"
        + normal +
        "\n❄️━━━━━━━━━━━━━━❄️\n"
        "🌌 استاک Mirage\n"
        + mirage +
        "\n❄️━━━━━━━━━━━━━━❄️\n"
        "🤖 @BloxMarketBot"
    )


def send_message(message):
    r = requests.post(
        API_URL,
        json={"chat_id": CHAT_ID, "text": message},
        timeout=30
    )
    r.raise_for_status()
    print("Rubika response:", r.text)


def main():
    previous = None
    print("BLOX MARKET started")

    while True:
        try:
            current = get_stock()

            if current != previous:
                send_message(make_message(current))
                previous = current
                print("Stock changed or first update sent")

        except Exception as e:
            print("Error:", e)

        time.sleep(60)


if __name__ == "__main__":
    main()
