#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بات ارسال خودکار نرخ‌های ارز و طلا - نساج‌یار
پلتفرم‌ها: بله، تلگرام، روبیکا و ایتا (چند کانال)
"""

import os
import requests
from datetime import datetime
import pytz

# تنظیمات بله (چند کانال با کاما) - پشتیبانی از نام قدیمی BALE_CHAT_ID
BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
bale_chat_ids_raw = os.getenv("BALE_CHAT_IDS", "") or os.getenv("BALE_CHAT_ID", "")
BALE_CHAT_IDS = [cid.strip() for cid in bale_chat_ids_raw.split(",") if cid.strip()]

# تنظیمات تلگرام (چند کانال با کاما) - پشتیبانی از نام قدیمی TELEGRAM_CHAT_ID
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
telegram_channels_raw = os.getenv("TELEGRAM_CHANNELS", "") or os.getenv("TELEGRAM_CHAT_ID", "")
TELEGRAM_CHANNELS = [ch.strip() for ch in telegram_channels_raw.split(",") if ch.strip()]

# تنظیمات روبیکا (چند کانال با کاما) - اختیاری
RUBIKA_TOKEN = os.getenv("RUBIKA_BOT_TOKEN")
rubika_chats_raw = os.getenv("RUBIKA_CHAT_IDS", "")
RUBIKA_CHAT_IDS = [cid.strip() for cid in rubika_chats_raw.split(",") if cid.strip()]

# تنظیمات ایتا از طریق ایتایار (هر کانال توکن خودش را دارد) - اختیاری
# فرمت: توکن:chat_id,توکن:chat_id
EITAA_ACCOUNTS = [
    part.strip() for part in os.getenv("EITAA_ACCOUNTS", "").split(",") if part.strip()
]

API_URL = "https://nerkhara.com/api/v1/latest.json"
TEHRAN_TZ = pytz.timezone("Asia/Tehran")

# لیست اقلام و فرمت نمایش دقیق درخواست شده
CURRENCIES_ORDER = [
    ("usd", "🔸 دلار آمریکا"),
    ("eur", "🔸 یورو"),
    ("cny", "🔸 یوان چین"),
    ("try", "🔸 لیر ترکیه"),
    ("aed", "🔸 درهم امارات"),
    ("usdt", "🔸 تتر"),
]

# انس جهانی طلا (واحد دلار)
OUNCE_KEY = "xau"
OUNCE_LABEL = "🌍 انس جهانی طلا"

GOLD_ORDER = [
    ("gold-24k", "🔹 طلای ۲۴ عیار (گرم)"),
    ("gold-18k", "🔹 طلای ۱۸ عیار (گرم)"),
    ("gold-mesghal", "🔹 طلای آب‌شده (مثقال)"),
    ("coin-emami", "🔹 سکه امامی"),
    ("coin-bahar-azadi", "🔹 سکه بهار آزادی"),
    ("coin-half", "🔹 نیم‌سکه"),
    ("coin-quarter", "🔹 ربع‌سکه"),
    ("coin-gram", "🔹 سکه گرمی"),
]

# لینک‌های کانال‌ها و شبکه‌های اجتماعی
LINKS = {
    "website": "https://www.nassajyar.com/",
    "instagram": "https://www.instagram.com/nassajyar_textile_machines",
    "telegram": "https://t.me/nasajyar",
    "eitaa": "https://eitaa.com/nassajyar",
    "rubika": "https://rubika.ir/nassajyar2",
    "bale": "https://ble.ir/nassajyar",
}


def fetch_rates():
    """دریافت نرخ‌ها از API نرخ‌آرا"""
    try:
        response = requests.get(API_URL, timeout=15)
        if response.status_code == 200:
            return response.json()
        print(f"Error fetching API: {response.status_code}")
    except Exception as e:
        print(f"Exception fetching API: {e}")
    return None


def format_price(value):
    """عدد را با جداکننده هزارگان (کاما) و واحد تومان برمی‌گرداند"""
    if value is None:
        return "نامشخص"
    try:
        return f"{round(float(value)):,}"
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
    """ساخت پیام مطابق فرمت تأییدشده مدیر"""
    now = datetime.now(TEHRAN_TZ)
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%Y/%m/%d")

    lines = [
        "📊 آخرین نرخ‌های بازار ارز و طلا (تومان)",
        ""
    ]

    items = data.get("items", [])
    item_dict = {item.get("id"): item for item in items}

    # ارزها
    for key, label in CURRENCIES_ORDER:
        if key in item_dict:
            price = format_price(item_dict[key].get("price"))
            lines.append(f"{label}: {price}")

    lines.append("")

    # انس جهانی طلا
    if OUNCE_KEY in item_dict:
        ounce_price = format_ounce(item_dict[OUNCE_KEY].get("price"))
        lines.append(f"{OUNCE_LABEL}: {ounce_price}")

    # طلا و سکه
    for key, label in GOLD_ORDER:
        if key in item_dict:
            price = format_price(item_dict[key].get("price"))
            lines.append(f"{label}: {price}")

    lines.append("")
    lines.append(f"⏱️ تاریخ و زمان: {time_str} | {date_str}")
    lines.append(f"🌐 منبع: [نرخ آرا](https://nerkhara.com/)")
    lines.append("")
    lines.append("💎 نساج‌یار | بازار تخصصی ماشین‌آلات، قطعات و مواد اولیه نساجی")
    lines.append("")
    lines.append("🌐 وبسایت رسمی نساج‌یار")
    lines.append(LINKS["website"])
    lines.append("")
    lines.append(f"🔵 [اینستاگرام نساج یار]({LINKS['instagram']})")
    lines.append(f"🔵 [کانال تلگرام]({LINKS['telegram']})")
    lines.append(f"🔵 [کانال ایتا]({LINKS['eitaa']})")
    lines.append(f"🔵 [کانال روبیکا]({LINKS['rubika']})")
    lines.append(f"🔵 [کانال بله]({LINKS['bale']})")
    lines.append("")
    lines.append("📞 ارتباط با نساج یار")
    lines.append("📱 \u200e09135889308\u200e")
    lines.append("☎️ \u200e03145367622-24\u200e")
    lines.append("✉️ info@nassajyar.com")
    lines.append("✉️ nassajyar@gmail.com")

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


def send_to_rubika(text):
    """ارسال به کانال‌های روبیکا (ربات باید ادمین کانال باشد)"""
    if not RUBIKA_TOKEN or not RUBIKA_CHAT_IDS:
        print("Rubika token or chat_ids are missing. (skipped)")
        return

    url = f"https://botapi.rubika.ir/v3/{RUBIKA_TOKEN}/sendMessage"
    for chat_id in RUBIKA_CHAT_IDS:
        payload = {"chat_id": chat_id, "text": text}
        try:
            res = requests.post(url, json=payload, timeout=15)
            print(f"Rubika ({chat_id}) response status: {res.status_code}")
            if res.status_code != 200:
                print(f"⚠️ خطای روبیکا برای {chat_id}: {res.text}")
        except Exception as e:
            print(f"Error sending to Rubika ({chat_id}): {e}")


def send_to_eitaa(text):
    """ارسال به کانال‌های ایتا از طریق سرویس ایتایار (توکن:chat_id)"""
    if not EITAA_ACCOUNTS:
        print("Eitaa accounts are missing. (skipped)")
        return

    for entry in EITAA_ACCOUNTS:
        token, _, chat_id = entry.partition(":")
        token, chat_id = token.strip(), chat_id.strip()
        if not token or not chat_id:
            print(f"⚠️ فرمت ایتا نامعتبر است: {entry}")
            continue
        url = f"https://eitaayar.ir/api/{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": text}
        try:
            res = requests.post(url, json=payload, timeout=15)
            print(f"Eitaa ({chat_id}) response status: {res.status_code}")
            if res.status_code != 200:
                print(f"⚠️ خطای ایتا برای {chat_id}: {res.text}")
        except Exception as e:
            print(f"Error sending to Eitaa ({chat_id}): {e}")


def main():
    print("در حال دریافت داده‌ها...")
    data = fetch_rates()
    if not data:
        print("داده‌ای از API دریافت نشد.")
        return

    message = format_message(data)
    print(message)
    print("=" * 40)

    print("در حال ارسال به کانال‌های بله...")
    send_to_bale(message)

    print("در حال ارسال به کانال‌های تلگرام...")
    send_to_telegram_channels(message)

    print("در حال ارسال به کانال‌های روبیکا...")
    send_to_rubika(message)

    print("در حال ارسال به کانال‌های ایتا...")
    send_to_eitaa(message)
    print("پایان عملیات.")


if __name__ == "__main__":
    main()
