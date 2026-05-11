import asyncio
import requests
from telegram import Bot
from telegram.error import TelegramError
import schedule
import time

# ===== НАСТРОЙКИ (замените на свои!) =====
BOT_TOKEN = "8781206594:AAGRSoWJTpW1NkyFEqihRvyIsRiK3AkzHXY"   # Вставьте ваш токен от @BotFather
CHAT_ID = "1055521463"        # Вставьте ваш Chat ID
# ===========================================

# Координаты Брянска
LAT = 53.242
LON = 34.365

async def get_tomorrow_weather():
    """
    Получает прогноз погоды на завтра для Брянска (температура, описание, осадки).
    """
    params = {
        "latitude": LAT,
        "longitude": LON,
        "daily": "temperature_2m_max,temperature_2m_min,weathercode,precipitation_sum",
        "timezone": "Europe/Moscow",
        "forecast_days": 2
    }
    response = requests.get("https://api.open-meteo.com/v1/forecast", params=params)
    data = response.json()

    if "daily" not in data:
        return None

    tomorrow_index = 1
    temp_max = data["daily"]["temperature_2m_max"][tomorrow_index]
    temp_min = data["daily"]["temperature_2m_min"][tomorrow_index]
    weather_code = data["daily"]["weathercode"][tomorrow_index]
    precip = data["daily"]["precipitation_sum"][tomorrow_index]

    weather_desc = get_weather_description(weather_code)

    return {
        "temp_max": round(temp_max),
        "temp_min": round(temp_min),
        "description": weather_desc,
        "precipitation": round(precip, 1)   # округляем до 1 знака
    }

def get_weather_description(code):
    """Возвращает описание погоды по WMO code."""
    weather_dict = {
        0: "Ясно ☀️",
        1: "В основном ясно 🌤️",
        2: "Переменная облачность ⛅",
        3: "Пасмурно ☁️",
        45: "Туман 🌫️",
        51: "Лёгкая морось 💧",
        53: "Морось 💧",
        55: "Сильная морось 💧💧",
        56: "Ледяная морось ❄️💧",
        57: "Сильная ледяная морось ❄️💧💧",
        61: "Небольшой дождь 🌧️",
        63: "Дождь 🌧️",
        65: "Сильный дождь 🌧️🌧️",
        66: "Ледяной дождь 🌧️❄️",
        67: "Сильный ледяной дождь 🌧️❄️",
        71: "Небольшой снег 🌨️",
        73: "Снег 🌨️",
        75: "Сильный снег 🌨️🌨️",
        77: "Снежные зёрна 🌨️",
        80: "Небольшой ливень ☔",
        81: "Ливень ☔☔",
        82: "Сильный ливень ☔☔☔",
        85: "Небольшой снегопад ❄️",
        86: "Сильный снегопад ❄️❄️",
        95: "Гроза ⛈️",
    }
    return weather_dict.get(code, "Переменная облачность ☁️")

async def send_daily_forecast():
    """Основная функция, формирует и отправляет прогноз."""
    try:
        forecast = await get_tomorrow_weather()
        if forecast is None:
            await send_message("Не удалось получить данные о погоде 😔")
            return

        message = (
            f"📅 *Прогноз погоды в Брянске на завтра*\n\n"
            f"🌡️ Температура днём: *{forecast['temp_max']}°C*\n"
            f"🌡️ Температура ночью: *{forecast['temp_min']}°C*\n"
            f"☁️ {forecast['description']}\n"
            f"💧 Осадки: *{forecast['precipitation']} мм*\n"
        )

        # Дополнительная расшифровка осадков
        if forecast['precipitation'] == 0:
            message += "☀️ Осадков не ожидается.\n"
        elif forecast['precipitation'] < 2:
            message += "🌦️ Небольшие осадки, возможен кратковременный дождь или снег.\n"
        elif forecast['precipitation'] < 10:
            message += "🌧️ Ожидаются заметные осадки, не забудьте зонт или непромокаемую одежду.\n"
        else:
            message += "☔ Сильные осадки, лучше остаться дома или хорошо экипироваться.\n"

        # Совет по температуре (оставляем)
        if forecast['temp_max'] < 0:
            message += "\n❄️ На улице будет холодно! Не забудьте тёплую куртку и шапку."
        elif forecast['temp_max'] < 15:
            message += "\n🧥 Будет прохладно, лучше надеть куртку или пальто."
        elif forecast['temp_max'] < 25:
            message += "\n😊 Хорошая погода, можно одеваться по сезону!"
        else:
            message += "\n🕶️ Ожидается жара! Пейте больше воды, носите лёгкую одежду, не забывайте про головной убор."

        await send_message(message)

    except Exception as e:
        print(f"Произошла ошибка: {e}")
        await send_message("Извините, произошла ошибка при получении прогноза 😔")

async def send_message(text):
    bot = Bot(token=BOT_TOKEN)
    await bot.send_message(chat_id=CHAT_ID, text=text, parse_mode="Markdown")
    print("Сообщение отправлено!")

def job_wrapper():
    asyncio.run(send_daily_forecast())

if __name__ == "__main__":
    # Отправка каждый день в 18:00
    schedule.every().day.at("18:00").do(job_wrapper)
    print("Бот для Брянска запущен и будет отправлять прогноз на завтра каждый день в 18:00")

    while True:
        schedule.run_pending()
        time.sleep(60)