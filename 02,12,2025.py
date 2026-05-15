import sqlite3
import requests
import json
import datetime
import time

# === НАСТРОЙКИ ВАШЕГО МАГАЗИНА ===
MY_SHOP_NAME = "QPick"
MY_MERCHANT_ID = "16033005"
CITY_ID = "790000000"  # Код города (790000000 - Шымкент)
UNDERCUT_STEP = 1.0  # На сколько тенге делаем дешевле

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Content-Type': 'application/json; charset=UTF-8',
    'Origin': 'https://kaspi.kz',
    'Referer': 'https://kaspi.kz/'
}

print("1. Подключаемся к базе данных kaspi_db.db...")
# Подключаемся к файлу БД (он должен лежать в той же папке, что и скрипт)
conn = sqlite3.connect('kaspi_db.db')
cursor = conn.cursor()

try:
    # Пытаемся получить список товаров. 
    # ВАЖНО: Убедитесь, что названия вашей таблицы и колонок совпадают с этими:
    cursor.execute("SELECT sku, item_id, min_price, max_price FROM products")
    items = cursor.fetchall()
except sqlite3.OperationalError as e:
    print(f"\n❌ Ошибка чтения БД: {e}")
    print("Убедитесь, что в вашей базе есть таблица 'products' с колонками: sku, item_id, min_price, max_price")
    exit()

if not items:
    print("База данных подключена, но список товаров пуст. Добавьте товары в таблицу.")
    exit()

print(f"Найдено товаров для проверки: {len(items)}\n")

# Начинаем формировать внутренность XML файла
xml_offers_content = ""

# 2. Перебираем каждый товар из базы
for index, item in enumerate(items, 1):
    sku, item_id, min_price, max_price = item
    print(f"[{index}/{len(items)}] Проверяем товар SKU: {sku} (ID: {item_id})...")

    api_url = f'https://kaspi.kz/yml/offer-view/offers/{item_id}'
    payload = {
        "cityId": CITY_ID,
        "id": str(item_id),
        "limit": 64,
        "page": 0,
        "sort": True,
        "installationId": "-1"
    }

    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=10)
        final_price = max_price  # По умолчанию ставим максимум

        if response.status_code == 200:
            data = response.json()
            if data.get("offers"):
                lowest_competitor_price = float('inf')

                for offer in data["offers"]:
                    merchant = offer.get("merchantName")
                    price = float(offer.get("price"))

                    if merchant != MY_SHOP_NAME:
                        if price < lowest_competitor_price:
                            lowest_competitor_price = price

                # Вычисляем нашу цену
                new_my_price = lowest_competitor_price - UNDERCUT_STEP

                if new_my_price < min_price:
                    final_price = min_price
                    print(f"   -> Уперлись в дно. Ставим MIN: {final_price} тг")
                elif lowest_competitor_price > max_price:
                    final_price = max_price
                    print(f"   -> Конкуренты дорогие. Ставим MAX: {final_price} тг")
                else:
                    final_price = new_my_price
                    print(f"   -> Перебили конкурента! Новая цена: {final_price} тг")
            else:
                print(f"   -> Конкурентов нет. Ставим MAX: {final_price} тг")
        else:
            print(f"   -> ❌ Ошибка ответа Kaspi (код {response.status_code})")

        # 3. Обновляем текущую цену в базе данных
        cursor.execute("UPDATE products SET current_my_price = ? WHERE sku = ?", (final_price, sku))
        conn.commit()

        # Добавляем товар в структуру XML (округляем до целого)
        final_price_int = int(final_price)
        xml_offers_content += f"""
        <offer sku="{sku}">
            <model>Товар из БД</model>
            <availabilities>
                <availability available="yes" storeId="PP1"/>
            </availabilities>
            <price>{final_price_int}</price>
        </offer>"""

        # Делаем паузу 1.5 секунды между запросами, чтобы имитировать человека
        time.sleep(1.5)

    except Exception as e:
        print(f"   -> ❌ Системная ошибка с товаром {sku}: {e}")

# Закрываем соединение с БД
conn.close()

# 4. Генерируем итоговый XML
print("\n3. Сохраняем все данные в price.xml...")
current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

xml_document = f"""<?xml version="1.0" encoding="utf-8"?>
<kaspi_catalog date="{current_time}" xmlns="kaspiShopping" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="kaspiShopping http://kaspi.kz/kaspishopping.xsd">
    <company>{MY_SHOP_NAME}</company>
    <merchantid>{MY_MERCHANT_ID}</merchantid>
    <offers>{xml_offers_content}
    </offers>
</kaspi_catalog>"""

with open("price.xml", "w", encoding="utf-8") as file:
    file.write(xml_document)

print("✅ ГОТОВО! Бот успешно обновил цены в базе и создал свежий price.xml.")