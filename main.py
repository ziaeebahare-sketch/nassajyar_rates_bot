import os
import requests
from datetime import datetime
import pytz

# دریافت متغیرها از گیت‌هاب سکرتز
BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
BALE_CHAT_ID = os.getenv("BALE_CHAT_ID")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

API_URL = "https://nerkhara.com/api/v1/latest.json"
TEHRAN_TZ = pytz.timezone("Asia/Tehran")

def fetch_rates():
    try:
        response = requests.get(API_URL, timeout=15)
        if response.status_code == 200:
            return response.json()
        print(f"Error fetching API. Status: {response.status_code}")
    except Exception as e:
        print(f"Exception fetching API: {e}")
    return None

def format_message(data):
    now = datetime.now(TEHRAN_TZ).strftime("%Y/%m/%d - %H:%M")
    msg = f"📊 نرخ‌های لحظه‌ای ارز، طلا و سکه\n"
    msg += f"🕒 زمان بروزرسانی: {now}\n\n"
    
    items = data.get("items", [])
    if items:
        for item in items:
            name = item.get("name", "")
            price = item.get("price", "")
            msg += f"▫️ {name}: {price} تومان\n"
    else:
        msg += "اطلاعاتی در دسترس نیست.\n"
        
    msg += "\nمنبع: نساج‌یار / نرخ‌آرا"
    return msg

def send_to_bale(text):
    if not BALE_TOKEN or not BALE_CHAT_ID:
        print("Bale credentials missing.")
        return
    url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"
    payload = {
        "chat_id": BALE_CHAT_ID,
        "text": text,
        "reply_markup": {
            "inline_keyboard": [
                [{"text": "🌐 مشاهده آنلاین نرخ‌ها", "url": "https://nerkhara.com"}]
            ]
        }
    }
    try:
        res = requests.post(url, json=payload, timeout=10)
        print(f"Bale status: {res.status_code}")
        if res.status_code != 200:
            print(f"Bale detail: {res.text}")
    except Exception as e:
        print(f"Error sending to Bale: {e}")

def send_to_telegram(text):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram credentials missing.")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "reply_markup": {
            "inline_keyboard": [
                [{"text": "🌐 مشاهده آنلاین نرخ‌ها", "url": "https://nerkhara.com"}]
            ]
        }
    }
    try:
        res = requests.post(url, json=payload, timeout=10)
        print(f"Telegram status: {res.status_code}")
        if res.status_code != 200:
            print(f"Telegram detail: {res.text}")
    except Exception as e:
        print(f"Error sending to Telegram: {e}")

def main():
    print("در حال دریافت نرخ‌ها...")
    data = fetch_rates()
    if not data:
        print("عدم موفقیت در دریافت داده.")
        return
    
    message = format_message(data)
    send_to_bale(message)
    send_to_telegram(message)

if __name__ == "__main__":
    main()
