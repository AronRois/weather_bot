import requests

def get_weather(city):
    # Поиск координат города
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
    try:
        geo_response = requests.get(geo_url).json()
    except:
        return None, "Ошибка соединения с сервером"
    
    if not geo_response.get("results"):
        return None, f"Город '{city}' не найден"
    
    lat = geo_response["results"][0]["latitude"]
    lon = geo_response["results"][0]["longitude"]
    name = geo_response["results"][0]["name"]
    country = geo_response["results"][0].get("country", "")
    
    # Запрос текущей погоды
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    weather_response = requests.get(weather_url).json()
    current = weather_response["current_weather"]
    temp = current["temperature"]
    wind = current["windspeed"]
    
    return name, country, temp, wind

if __name__ == "__main__":
    city = input("Введите название города: ")
    result = get_weather(city)
    if result[0] is None:
        print(result[1])
    else:
        name, country, temp, wind = result
        print(f"\nПогода в {name}, {country}:")
        print(f"Температура: {temp}°C")
        print(f"Ветер: {wind} км/ч")
    # Советы
    if temp < 0:
        print("❄️ Ща минус, тебе пизда")
    elif temp < 15:
        print("🧥 меньше 15")
    elif temp == 0:
        print("🧥 ща ноль")
    elif temp < 25:
        print("😊 Совет: приятная погода, можно гулять.")
    else:
        print("🕶️ Совет: жарко, пей воду и носи лёгкую одежду.")