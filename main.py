#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بات ارسال خودکار نرخهای ارز و طلا - نساجیار
پلتفرمها: بله (چند کانال)، تلگرام (چند کانال)
"""

import os
import requests
from datetime import datetime
import pytz

# تنظیمات بله (چند کانال با کاما)
BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
bale_chat_ids_raw = os.getenv("BALE_CHAT_IDS", "")
BALE_CHAT_IDS = [cid.strip() for cid in bale_chat_ids_raw.split(",") if cid.strip()]

# تنظیمات تلگرام (چند کانال با کاما)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
telegram_channels_raw = os.getenv("TELEGRAM_CHANNELS", "")
TELEGRAM_CHANNELS = [ch.strip() for ch in telegram_channels_raw.split(",") if ch.strip()]

API_URL = "https://nerkhara.com/api/v1/latest.json"
TEHRAN_TZ = pytz.timezone("Asia/Tehran")

CURRENCIES_ORDER = [
    ("eur", "✅ یورو"),
    ("usd", "🔸 دلار آمریکا"),
    ("usdt", "🔸 تتر"),
    ("aed", "🔸 درهم امارات"),
    ("cny", "🔸 یوان چین"),
    ("try", "🔸 لیر ترکیه"),
]

GOLD_ORDER = [
    ("gold-24k", "🔹 طلای ۲۴ عیار (گرم)"),
    ("gold-18k", "🔹 طلای ۱۸ عیار"),
    ("gold-mesghal", "🔹 طلای آب شده (مثقال)"),
    ("coin-emami", "🔹 سکه امامی"),
    ("coin-bahar-azadi", "🔹 سکه بهار آزادی"),
    ("coin-half", "🔹 نیم سکه"),
    ("coin-quarter", "🔹 ربع سکه"),
    ("coin-gram", "🔹 سکه گرمی"),
]

# انس جهانی طلا (واحد دلار)
OUNCE_KEY = "xau"
OUNCE_LABEL = "🌍 انس جهانی طلا"


def fetch_rates():
    """دریافت نرخها از API نرخآرا"""
    try:
        response = requests.get(API_URL, timeout=15)
        if response.status_code == 200:
            return response.json()
        print(f"Error fetching API: {response.status_code}")
    except Exception as e:
        print(f"Exception fetching API: {e}")
    return None


def format_price(value):
    """عدد را با جداکننده هزارگان (کاما) و واحد تومان برمیگرداند"""
    if value is None:
        return "نامشخص"
    try:
        return f"{round(float(value)):,} تومان"
    except (TypeError, ValueError):
        return "نامشخص"


def format_ounce(value):
    """قیمت انس جهانی با کاما و دو رقم اعشار به دلار"""
    if value is None:
        return "نامشخص"
    try:
        return f"{float(value):,.2f} دلار"
    except (TypeError, ValueError):
        return "نامشخص"


def format_message(data):
    """ساخت پیام فرمتشده با لینکهای فعال"""
    now = datetime.now(TEHRAN_TZ)
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%Y/%m/%d")

    lines = [
        "📊 *آخرین نرخهای بازار*",
        ""
    ]

    items = data.get("items", [])
    item_dict = {item.get("id"): item for item in items}

    # ارزها
    for key, label in CURRENCIES_ORDER:
        if key in item_dict:
            price = format_price(item_dict[key].get("price"))
            lines.append(f"{label} : {price}")

    lines.append("")

    # طلا و سکه
    for key, label in GOLD_ORDER:
        if key in item_dict:
            price = format_price(item_dict[key].get("price"))
            lines.append(f"{label} : {price}")

    # انس جهانی طلا (دلاری)
    if OUNCE_KEY in item_dict:
        ounce_price = format_ounce(item_dict[OUNCE_KEY].get("price"))
        lines.append(f"{OUNCE_LABEL} : {ounce_price}")

    lines.append("")
    lines.append(f"⏱️ تاریخ و زمان: {time_str} - {date_str}")
    lines.append("🌐 منبع: [نرخ آرا](https://nerkhara.com/)")
    lines.append("🤖 [کانال رسمی نساج یار](https://www.nassajyar.com/)")
    lines.append("📸 [اینستاگرام نساج یار](https://www.instagram.com/nassajyar_textile_machines)")
    lines.append("📧 ایمیل: info@nassajyar.com")
    lines.append("📞 تماس از داخل ایران: \u200e09135889308\u200e")
    lines.append("📞 تماس از خارج ایران: \u200e00989133298711\u200e")


    return "\n".join(lines)


def send_to_bale(text):
    """ارسال به چند کانال بله"""
    if not BALE_TOKEN or not BALE_CHAT_IDS:
        print("Bale token or chat_ids are missing.")
        return

    url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"
    for chat_id in BALE_CHAT_IDS:
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }
        try:
            res = requests.post(url, json=payload, timeout=10)
            print(f"Bale response for {chat_id} - status: {res.status_code}")
            if res.status_code != 200:
                print(f"⚠️ خطای بله برای {chat_id}: {res.text}")
        except Exception as e:
            print(f"Error sending to Bale ({chat_id}): {e}")


def send_to_telegram_channels(text):
    """ارسال به چند کانال تلگرام"""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHANNELS:
        print("Telegram token or channels are missing.")
        return

    for channel in TELEGRAM_CHANNELS:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {
            "chat_id": channel,
            "text": text,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True
        }
        try:
            res = requests.post(url, json=payload, timeout=10)
            print(f"Telegram ({channel}) response status: {res.status_code}")
            if res.status_code != 200:
                print(f"⚠️ خطای تلگرام برای {channel}: {res.text}")
        except Exception as e:
            print(f"Error sending to Telegram ({channel}): {e}")


def main():
    print("در حال دریافت دادهها...")
    data = fetch_rates()
    if not data:
        print("دادهای از API دریافت نشد.")
        return

    message = format_message(data)

    print("در حال ارسال به کانالهای بله...")
    send_to_bale(message)

    print("در حال ارسال به کانالهای تلگرام...")
    send_to_telegram_channels(message)
    print("پایان عملیات.")


if __name__ == "__main__":
    main()
