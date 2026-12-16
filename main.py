
import os
import time
import re
import json
import requests
from bs4 import BeautifulSoup

TOKEN = os.environ["RUBIKA_TOKEN"]
CHAT_ID = os.environ["RUBIKA_CHAT_ID"]

STOCK_URL = "https://fruityblox.com/stock"
API_URL = f"https://botapi.rubika.ir/v3/{TOKEN}/sendMessage"

HEADERS = {"User-Agent": "Mozilla/5.0"}


def names_from_items(items):
    names = []
    for item in items:
        if isinstance(item, dict):
            name = item.get("name")
        else:
            name = str(item)

        if name:
            names.append(name.strip())

    return names


def get_stock():
    response = requests.get(
        STOCK_URL, headers=HEADERS, timeout=30
    )
    response.raise_for_status()
    html = response.text

    # روش اول: خواندن داده‌های تعبیه‌شده در صفحه
    match = re.search(
        r'\{\\"normal\\":(\[.*?\]),\\"mirage\\":(\[.*?\])',
        html,
        re.S
    )

    if match:
        try:
            normal_data = json.loads(
                match.group(1).replace('\\"', '"').replace('\\\\', '\\')
            )
            mirage_data = json.loads(
                match.group(2).replace('\\"', '"').replace('\\\\', '\\')
            )

            normal = names_from_items(normal_data)
            mirage = names_from_items(mirage_data)

            if normal and mirage:
                return {
                    "Normal": normal,
                    "Mirage": mirage
                }
        except Exception:
            pass

    # روش دوم: خواندن کارت‌های نمایش‌داده‌شده در HTML
    soup = BeautifulSoup(html, "html.parser")
    result = {}

    for section in soup.find_all("section"):
        heading = section.find("h2")
        if not heading:
            continue

        label = heading.get_text(strip=True).lower()

        if label.startswith("mirage"):
            key = "Mirage"
        elif label.startswith("normal"):
            key = "Normal"
        else:
            continue

        fruits = []

        for link in section.select('a[href^="/items/"]'):
            h3 = link.find("h3")
            if h3:
                name = h3.get_text(strip=True)
                if name:
                    fruits.append(name)

        result[key] = fruits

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
    response = requests.post(
        API_URL,
        json={"chat_id": CHAT_ID, "text": message},
        timeout=30
    )
    response.raise_for_status()
    print("Rubika response:", response.text)


def main():
    previous = None
    print("BLOX MARKET started")

    while True:
        try:
            current = get_stock()

            if current != previous:
                send_message(make_message(current))
                previous = current
                print("Stock update sent")

        except Exception as error:
            print("Error:", error)

        time.sleep(60)


if __name__ == "__main__":
    main()
