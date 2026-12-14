import os
import requests
from datetime import datetime
import pytz

BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
BALE_CHAT_ID = os.getenv("BALE_CHAT_ID")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

API_URL = "https://nerkhara.com/api/v1/latest.json"
TEHRAN_TZ = pytz.timezone("Asia/Tehran")

# اقلام منتخب و اولویت‌بندی‌شده
CURRENCIES = [
    "دلار آمریکا (بازار آزاد)",
    "تتر",
    "یورو",
    "درهم امارات",
    "پوند انگلیس",
    "یوان چین",
    "لیر ترکیه"
]

GOLD_AND_COINS = [
    "طلای ۱۸ عیار (گرم)",
    "مثقال طلا",
    "سکه امامی",
    "سکه بهار آزادی",
    "نیم سکه",
    "ربع سکه",
    "سکه گرمی",
    "انس طلا"
]

def fetch_rates():
    try:
        response = requests.get(API_URL, timeout=15)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error fetching API: {e}")
    return None

def format_price(value):
    try:
        val = float(value)
        if val.is_integer():
            return f"{int(val):,}"
        return f"{val:,.2f}"
    except (ValueError, TypeError):
        return str(value)

def format_message(data):
    now = datetime.now(TEHRAN_TZ).strftime("%Y/%m/%d - %H:%M")
    
    # تفکیک و استخراج مقادیر به صورت نام فارسی
    rates = {}
    for item in data.get("items", []):
        raw_name = item.get("name")
        if isinstance(raw_name, dict):
            fa_name = raw_name.get("fa", "").strip()
        else:
            fa_name = str(raw_name).strip()
            
        rates[fa_name] = format_price(item.get("price", "-"))

    msg = f"📊 نرخ‌های لحظه‌ای ارز، طلا و سکه\n"
    msg += f"🕒 زمان بروزرسانی: {now}\n\n"

    # بخش ارزها
    msg += "💵 **بازار ارز:**\n"
    for cur in CURRENCIES:
        if cur in rates:
            msg += f"▫️ {cur}: {rates[cur]} تومان\n"

    msg += "\n🪙 **طلا و مسکوکات:**\n"
    for item in GOLD_AND_COINS:
        if item in rates:
            unit = "دلار" if "انس" in item else "تومان"
            msg += f"▫️ {item}: {rates[item]} {unit}\n"

    msg += "\n📍 منبع: نساج‌یار / نرخ‌آرا"
    return msg

def get_keyboard():
    # دکمه شیشه‌ای برای رفرش
    return {
        "inline_keyboard": [
            [{"text": "🔄 بروزرسانی قیمت‌ها", "callback_data": "refresh_rates"}]
        ]
    }

def send_to_bale(text):
    if not BALE_TOKEN or not BALE_CHAT_ID:
        return
    url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"
    payload = {
        "chat_id": BALE_CHAT_ID,
        "text": text,
        "reply_markup": get_keyboard()
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Error Bale: {e}")

def send_to_telegram(text):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "reply_markup": get_keyboard()
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Error Telegram: {e}")

def main():
    data = fetch_rates()
    if data:
        msg = format_message(data)
        send_to_bale(msg)
        send_to_telegram(msg)

if __name__ == "__main__":
    main()
