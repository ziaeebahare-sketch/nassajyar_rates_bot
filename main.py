#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بات ارسال خودکار نرخ‌های ارز و طلا - نساج‌یار
پلتفرم‌ها: بله، تلگرام (چند کانال)
"""

import os
import requests
from datetime import datetime
import pytz

# تنظیمات بله (چند کانال)
BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
BALE_CHAT_IDS = os.getenv("BALE_CHAT_IDS", "").strip()

# تنظیمات تلگرام (چند کانال)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNELS = os.getenv("TELEGRAM_CHANNELS", "").strip()

# تنظیمات ایتا
EITA_API_TOKEN = os.getenv("EITA_API_TOKEN")
EITA_CHANNEL_ID = os.getenv("EITA_CHANNEL_ID", "").strip()

API_URL = "https://nerkhara.com/api/v1/latest.json"
TEHRAN_TZ = pytz.timezone("Asia/Tehran")

# لیست اقلام ارزی
CURRENCIES_ORDER = [
    ("یورو", "یورو", "✅"),
    ("دلار آمریکا (بازار آزاد)", "دلار آمریکا", "🔸"),
    ("تتر", "تتر", "🔸"),
    ("پوند انگلیس", "پوند انگلیس", "🔸"),
    ("درهم امارات", "درهم امارات", "🔸"),
    ("یوان چین", "یوان چین", "🔸"),
    ("لیر ترکیه", "لیر ترکیه", "🔸"),
    ("دینار کویت", "دینار کویت", "🔸"),
]

# لیست اقلام طلا و سکه
GOLD_ORDER = [
    ("طلای ۱۸ عیار (گرم)", "طلای ۱۸ عیار", "🔹"),
    ("سکه امامی", "سکه امامی", "🔹"),
    ("سکه بهار آزادی", "سکه بهار آزادی", "🔹"),
    ("نیم سکه", "نیم سکه", "🔹"),
    ("ربع سکه", "ربع سکه", "🔹"),
    ("سکه گرمی", "سکه گرمی", "🔹"),
]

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
    """فرمت‌دهی قیمت"""
    try:
        val = float(value)
        return f"{int(round(val)):,}"
    except (ValueError, TypeError):
        return str(value)

def build_rates_dict(data):
    """ساخت دیکشنری نرخ‌ها"""
    rates = {}
    for item in data.get("items", []):
        raw_name = item.get("name")
        if isinstance(raw_name, dict):
            fa_name = raw_name.get("fa", "").strip()
        else:
            fa_name = str(raw_name).strip()
        
        rates[fa_name] = format_price(item.get("price", "-"))
    return rates

def format_message(rates):
    """ساخت پیام فرمت‌شده"""
    now = datetime.now(TEHRAN_TZ)
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%Y/%m/%d")
    
    lines = ["📊 *آخرین نرخ‌های بازار*", ""]
    
    # ارزها
    for api_name, display_name, icon in CURRENCIES_ORDER:
        if api_name in rates:
            lines.append(f"{icon} {display_name} : {rates[api_name]}")
            
    lines.append("")
    
    # طلا و سکه
    for api_name, display_name, icon in GOLD_ORDER:
        if api_name in rates:
            lines.append(f"{icon} {display_name} : {rates[api_name]}")
            
    lines.append("")
    lines.append(f"⏱️ تاریخ و زمان: {time_str} - {date_str}")
    lines.append('🌐 منبع: [نرخ‌آرا](https://nerkhara.com/)')
    lines.append('🤖 [کانال رسمی نساج‌یار](https://www.nassajyar.com/)')
    
    return "\n".join(lines)

def send_to_bale_channels(text):
    """ارسال به چند کانال بله"""
    if not BALE_TOKEN:
        print("Bale token is missing.")
        return
    
    if not BALE_CHAT_IDS:
        print("Bale chat IDs are missing.")
        return
    
    chat_ids = [cid.strip() for cid in BALE_CHAT_IDS.split(",") if cid.strip()]
    
    for chat_id in chat_ids:
        url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }
        try:
            res = requests.post(url, json=payload, timeout=10)
            print(f"Bale response for {chat_id} - status: {res.status_code}")
        except Exception as e:
            print(f"Error sending to Bale {chat_id}: {e}")

def send_to_telegram_channels(text):
    """ارسال به چند کانال تلگرام"""
    if not TELEGRAM_TOKEN:
        print("Telegram token is missing.")
        return
    
    if not TELEGRAM_CHANNELS:
        print("Telegram channels list is empty.")
        return
    
    # جدا کردن کانال‌ها با کاما
    channels = [ch.strip() for ch in TELEGRAM_CHANNELS.split(",") if ch.strip()]
    
    for channel in channels:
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
        except Exception as e:
            print(f"Error sending to Telegram ({channel}): {e}")

def send_to_eita(text):
    """ارسال به ایتا از طریق ایتا یار"""
    if not EITA_API_TOKEN:
        print("Eita API token is missing.")
        return
    
    if not EITA_CHANNEL_ID:
        print("Eita channel ID is missing.")
        return
    
    url = "https://eitaayar.ir/api/app/sendMessage"
    payload = {
        "token": EITA_API_TOKEN,
        "chat_id": EITA_CHANNEL_ID,
        "text": text
    }
    try:
        res = requests.post(url, data=payload, timeout=10)
        print(f"Eita response status: {res.status_code}")
        if res.status_code == 200:
            print(f"Eita response: {res.json()}")
    except Exception as e:
        print(f"Error sending to Eita: {e}")

def main():
    print("در حال دریافت داده‌ها...")
    data = fetch_rates()
    if not data:
        print("داده‌ای از API دریافت نشد.")
        return
    
    rates = build_rates_dict(data)
    message = format_message(rates)
    
    print("در حال ارسال به بله...")
    send_to_bale_channels(message)
    
    print("در حال ارسال به تلگرام...")
    send_to_telegram_channels(message)
    
    print("در حال ارسال به ایتا...")
    send_to_eita(message)
    
    print("پایان عملیات.")

if __name__ == "__main__":
    main()
