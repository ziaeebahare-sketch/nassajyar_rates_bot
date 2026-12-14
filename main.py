from datetime import datetime
import logging
import os
import pytz
import requests

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

# متغیرها از Secrets گیت‌هاب خوانده می‌شوند
BALE_TOKEN = os.getenv("BALE_BOT_TOKEN")
BALE_CHAT_ID = os.getenv("BALE_CHAT_ID")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

API_URL = "https://nerkhara.com/api/v1/latest.json"
TEHRAN_TZ = pytz.timezone("Asia/Tehran")


def fetch_rates():import os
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
    """دریافت اطلاعات زنده از API نرخ‌آرا"""
    try:
        response = requests.get(API_URL, timeout=15)
        if response.status_code == 200:
            return response.json()
        print(f"Error fetching API. Status code: {response.status_code}")
    except Exception as e:
        print(f"Exception fetching API: {e}")
    return None

def format_message(data):
    """قالب‌بندی پیام برای ارسال"""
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
        
    msg += "\nمنبع: نرخ‌آرا"
    return msg

def send_to_bale(text):
    """ارسال پیام به پیام‌رسان بله همراه با دکمه شیشه‌ای"""
    if not BALE_TOKEN or not BALE_CHAT_ID:
        print("Bale credentials missing.")
        return
    url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"
    
    # دکمه شیشه‌ای برای بله
    inline_keyboard = {
        "inline_keyboard": [
            [
                {"text": "🌐 مشاهده آنلاین نرخ‌ها", "url": "https://nerkhara.com"}
            ]
        ]
    }
    
    payload = {
        "chat_id": BALE_CHAT_ID,
        "text": text,
        "reply_markup": inline_keyboard
    }
    try:
        res = requests.post(url, json=payload, timeout=10)
        print(f"Bale response status: {res.status_code}")
        if res.status_code != 200:
            print(f"Bale error detail: {res.text}")
    except Exception as e:
        print(f"Error sending to Bale: {e}")

def send_to_telegram(text):
    """ارسال پیام به تلگرام همراه با دکمه شیشه‌ای"""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram credentials missing.")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    
    # دکمه شیشه‌ای برای تلگرام
    inline_keyboard = {
        "inline_keyboard": [
            [
                {"text": "🌐 مشاهده آنلاین نرخ‌ها", "url": "https://nerkhara.com"}
            ]
        ]
    }
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "reply_markup": inline_keyboard
    }
    try:
        res = requests.post(url, json=payload, timeout=10)
        print(f"Telegram response status: {res.status_code}")
        if res.status_code != 200:
            print(f"Telegram error detail: {res.text}")
    except Exception as e:
        print(f"Error sending to Telegram: {e}")

def main():
    print("در حال دریافت نرخ‌ها...")
    data = fetch_rates()
    if not data:
        print("عدم موفقیت در دریافت داده.")
        return
    
    message = format_message(data)
    print("پیام آماده شد:")
    
    send_to_bale(message)
    send_to_telegram(message)

if __name__ == "__main__":
    main()

  """دریافت قیمت‌ها از API رسمی نرخ‌آرا"""
  try:
    res = requests.get(API_URL, timeout=15)
    res.raise_for_status()
    return res.json()
  except Exception as e:
    logging.error(f"خطا در ارتباط با وب‌سرویس: {e}")
    return None


def build_message(data):
  """قالب‌بندی متن رسمی و شکیل برای کانال‌ها"""
  if not data or not isinstance(data.get("items"), list):
    return "⚠️ در حال حاضر اطلاعات نرخ‌ها در دسترس نیست."

  items = {item["id"]: item for item in data["items"] if "id" in item}

  def get_p(key):
    val = items.get(key, {}).get("price", "۰")
    return f"{val:,.0f}" if isinstance(val, (int, float)) else str(val)

  now_str = datetime.now(TEHRAN_TZ).strftime("%H:%M - %Y/%m/%d")

  return (
      f"📊 **آخرین نرخ‌های بازار**\n\n"
      f"✅ یورو : {get_p('eur')}\n"
      f"🔸 دلار آمریکا : {get_p('usd')}\n"
      f"🔸 تتر : {get_p('usdt')}\n"
      f"🔸 پوند انگلیس : {get_p('gbp')}\n"
      f"🔸 درهم امارات : {get_p('aed')}\n"
      f"🔸 یوان چین : {get_p('cny')}\n"
      f"🔸 لیر ترکیه : {get_p('try')}\n"
      f"🔸 دینار کویت : {get_p('kwd')}\n\n"
      f"🔹 طلای ۱۸ عیار : {get_p('gold-18k')}\n"
      f"🔹 سکه امامی : {get_p('coin-emami')}\n"
      f"🔹 سکه بهار آزادی : {get_p('coin-bahar-azadi')}\n"
      f"🔹 نیم سکه : {get_p('coin-half')}\n"
      f"🔹 ربع سکه : {get_p('coin-quarter')}\n"
      f"🔹 سکه گرمی : {get_p('coin-gram')}\n\n"
      f"⏱ تاریخ و زمان: {now_str}\n"
      f"🌐 منبع: [نرخ‌آرا](https://nerkhara.com)\n"
      f"🤖 کانال رسمی نساج‌یار"
  )


def send_to_channels():
  """ارسال مستقیم به بله و تلگرام"""
  logging.info("شروع فرآیند دریافت و انتشار نرخ‌ها...")
  data = fetch_rates()
  if not data:
    logging.error("داده‌ای از API دریافت نشد. پایان عملیات.")
    return

  msg_text = build_message(data)

  # ارسال به کانال یا گروه بله
  if BALE_TOKEN and BALE_CHAT_ID:
    try:
      r = requests.post(
          f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage",
          json={
              "chat_id": BALE_CHAT_ID,
              "text": msg_text,
              "parse_mode": "Markdown",
          },
          timeout=15,
      )
      logging.info(f"وضعیت ارسال به بله: {r.status_code}")
    except Exception as e:
      logging.error(f"خطا در ارسال به بله: {e}")

  # ارسال به کانال تلگرام
  if TELEGRAM_TOKEN and TELEGRAM_CHAT_ID:
    try:
      r = requests.post(
          f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
          json={
              "chat_id": TELEGRAM_CHAT_ID,
              "text": msg_text,
              "parse_mode": "Markdown",
          },
          timeout=15,
      )
      logging.info(f"وضعیت ارسال به تلگرام: {r.status_code}")
    except Exception as e:
      logging.error(f"خطا در ارسال به تلگرام: {e}")


if __name__ == "__main__":
  send_to_channels()
