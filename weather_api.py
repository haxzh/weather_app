import requests
import datetime
import random
import time

def get_location_by_ip():
    """
    Detect user's location based on their public IP address.
    Returns:
        tuple: (lat_lon_str, city_name) or (None, None) if detection fails.
    """
    try:
        # Using ip-api.com (free, no key required for HTTP)
        response = requests.get("http://ip-api.com/json/", timeout=4)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                lat = data.get("lat")
                lon = data.get("lon")
                city = data.get("city")
                return f"{lat},{lon}", city
    except Exception as e:
        # Fallback to ipapi.co
        try:
            response = requests.get("https://ipapi.co/json/", timeout=4)
            if response.status_code == 200:
                data = response.json()
                if not data.get("error"):
                    lat = data.get("latitude")
                    lon = data.get("longitude")
                    city = data.get("city")
                    return f"{lat},{lon}", city
        except Exception:
            pass
    return None, None

def generate_mock_weather(city_name):
    """
    Generates extremely realistic mock data matching the WeatherAPI.com schema.
    This guarantees the app remains functional and interactive even without an API key.
    """
    # Seed based on city name to keep it semi-consistent during session updates
    random.seed(hash(city_name.lower()) % 10000)
    
    base_temp = random.uniform(10, 30)
    humidity = random.randint(30, 90)
    wind_kph = random.uniform(5, 30)
    pressure = random.randint(1005, 1025)
    vis_km = random.uniform(8, 10)
    uv = random.randint(1, 11)
    aqi_index = random.randint(1, 5) # 1: Good, 2: Moderate, 3: Unhealthy for sensitive groups, 4: Unhealthy, 5: Very Unhealthy
    
    conditions = [
        {"text": "Sunny", "code": 1000},
        {"text": "Partly cloudy", "code": 1003},
        {"text": "Cloudy", "code": 1006},
        {"text": "Overcast", "code": 1009},
        {"text": "Mist", "code": 1030},
        {"text": "Patchy rain nearby", "code": 1063},
        {"text": "Patchy snow nearby", "code": 1066},
        {"text": "Thundery outbreaks nearby", "code": 1087},
        {"text": "Light drizzle", "code": 1153},
        {"text": "Moderate rain", "code": 1189},
        {"text": "Heavy rain", "code": 1195},
        {"text": "Light snow", "code": 1213},
        {"text": "Moderate snow", "code": 1219},
        {"text": "Heavy snow", "code": 1225}
    ]
    
    # Pick a condition based on temperature
    if base_temp > 25:
        cond = random.choice(conditions[:4]) # Sunny, Partly Cloudy, Cloudy, Overcast
    elif base_temp < 5:
        cond = random.choice([c for c in conditions if "snow" in c["text"].lower() or c["text"] in ["Overcast", "Cloudy"]])
    else:
        cond = random.choice(conditions)
        
    local_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # Generate current weather
    current_data = {
        "temp_c": round(base_temp, 1),
        "temp_f": round(base_temp * 9/5 + 32, 1),
        "feelslike_c": round(base_temp + random.uniform(-2, 1), 1),
        "feelslike_f": round((base_temp + random.uniform(-2, 1)) * 9/5 + 32, 1),
        "condition": {
            "text": cond["text"],
            "icon": f"//cdn.weatherapi.com/weather/64x64/day/{cond['code']}.png",
            "code": cond["code"]
        },
        "wind_kph": round(wind_kph, 1),
        "wind_mph": round(wind_kph * 0.621371, 1),
        "wind_degree": random.randint(0, 360),
        "wind_dir": random.choice(["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]),
        "pressure_mb": pressure,
        "pressure_in": round(pressure * 0.02953, 2),
        "humidity": humidity,
        "cloud": random.randint(0, 100),
        "vis_km": round(vis_km, 1),
        "vis_miles": round(vis_km * 0.621371, 1),
        "uv": uv,
        "air_quality": {
            "co": round(random.uniform(150, 400), 1),
            "no2": round(random.uniform(10, 60), 1),
            "o3": round(random.uniform(20, 120), 1),
            "so2": round(random.uniform(1, 15), 1),
            "pm2_5": round(random.uniform(5, 75), 1),
            "pm10": round(random.uniform(10, 120), 1),
            "us-epa-index": aqi_index,
            "gb-defra-index": aqi_index
        }
    }
    
    # Generate forecast days (7 days)
    forecast_days = []
    start_date = datetime.date.today()
    
    for i in range(7):
        day_date = start_date + datetime.timedelta(days=i)
        
        # Slightly vary temperatures for other days
        day_base = base_temp + random.uniform(-4, 4)
        max_temp = day_base + random.uniform(2, 6)
        min_temp = day_base - random.uniform(2, 6)
        
        day_cond = random.choice(conditions)
        day_aqi = random.randint(1, 5)
        
        # Hourly data for this forecast day
        hourly_data = []
        for h in range(24):
            # Diurnal temperature cycle: coolest at 5am, warmest at 3pm
            hour_diff = -math_diurnal(h)
            h_temp = day_base + hour_diff + random.uniform(-1, 1)
            h_humidity = min(100, max(0, humidity - int(hour_diff * 3) + random.randint(-5, 5)))
            
            # Map hourly condition
            h_cond = day_cond
            if h in [0, 1, 2, 3, 4, 21, 22, 23]:
                h_icon_folder = "night"
                if h_cond["text"] == "Sunny":
                    h_cond = {"text": "Clear", "code": 1000}
            else:
                h_icon_folder = "day"
                
            hourly_data.append({
                "time": f"{day_date} {h:02d}:00",
                "time_epoch": int(time.mktime(datetime.datetime.combine(day_date, datetime.time(h, 0)).timetuple())),
                "temp_c": round(h_temp, 1),
                "temp_f": round(h_temp * 9/5 + 32, 1),
                "feelslike_c": round(h_temp + random.uniform(-1.5, 0.5), 1),
                "feelslike_f": round((h_temp + random.uniform(-1.5, 0.5)) * 9/5 + 32, 1),
                "condition": {
                    "text": h_cond["text"],
                    "icon": f"//cdn.weatherapi.com/weather/64x64/{h_icon_folder}/{h_cond['code']}.png",
                    "code": h_cond["code"]
                },
                "wind_kph": round(wind_kph + random.uniform(-5, 5), 1),
                "wind_mph": round((wind_kph + random.uniform(-5, 5)) * 0.621371, 1),
                "humidity": h_humidity,
                "pressure_mb": pressure + random.randint(-2, 2),
                "cloud": random.randint(0, 100),
                "chance_of_rain": random.randint(0, 90) if "rain" in day_cond["text"].lower() else random.randint(0, 20),
                "will_it_rain": 1 if "rain" in day_cond["text"].lower() and random.random() > 0.5 else 0,
                "chance_of_snow": random.randint(0, 90) if "snow" in day_cond["text"].lower() else random.randint(0, 10),
                "will_it_snow": 1 if "snow" in day_cond["text"].lower() and random.random() > 0.5 else 0,
                "vis_km": round(vis_km + random.uniform(-2, 1), 1),
                "uv": max(0, uv - abs(12-h)//2) if 6 <= h <= 18 else 0
            })
            
        forecast_days.append({
            "date": day_date.strftime("%Y-%m-%d"),
            "date_epoch": int(time.mktime(day_date.timetuple())),
            "day": {
                "maxtemp_c": round(max_temp, 1),
                "maxtemp_f": round(max_temp * 9/5 + 32, 1),
                "mintemp_c": round(min_temp, 1),
                "mintemp_f": round(min_temp * 9/5 + 32, 1),
                "avgtemp_c": round(day_base, 1),
                "avgtemp_f": round(day_base * 9/5 + 32, 1),
                "maxwind_kph": round(wind_kph + random.uniform(0, 10), 1),
                "avghumidity": round(humidity + random.uniform(-10, 10)),
                "totalprecip_mm": round(random.uniform(0, 15), 1) if "rain" in day_cond["text"].lower() else 0.0,
                "condition": {
                    "text": day_cond["text"],
                    "icon": f"//cdn.weatherapi.com/weather/64x64/day/{day_cond['code']}.png",
                    "code": day_cond["code"]
                },
                "uv": uv,
                "air_quality": {
                    "us-epa-index": day_aqi
                }
            },
            "astro": {
                "sunrise": "06:12 AM",
                "sunset": "07:48 PM",
                "moonrise": "09:15 PM",
                "moonset": "07:30 AM",
                "moon_phase": "Waxing Gibbous",
                "moon_illumination": "78"
            },
            "hour": hourly_data
        })
        
    # Generate potential weather alerts
    alerts_list = []
    if "heavy" in cond["text"].lower() or "thundery" in cond["text"].lower() or wind_kph > 25:
        alerts_list.append({
            "headline": f"Severe Weather Warning for {city_name}",
            "msgType": "Alert",
            "severity": "Moderate",
            "urgency": "Immediate",
            "areas": city_name,
            "category": "Met",
            "certainty": "Observed",
            "event": "High Winds / Heavy Precipitation Warning",
            "desc": f"An active weather system is causing elevated conditions in {city_name}. Expect strong winds up to {round(wind_kph*1.3)} kph, potential localized flooding, and slick road conditions. Exercise caution when traveling.",
            "instruction": "Secure outdoor items. Stay indoors if possible. Avoid driving through waterlogged areas."
        })
        
    mock_data = {
        "location": {
            "name": city_name.strip().title(),
            "region": "Mock Region",
            "country": "Mock Country",
            "lat": round(random.uniform(-90, 90), 4),
            "lon": round(random.uniform(-180, 180), 4),
            "tz_id": "UTC",
            "localtime": local_time
        },
        "current": current_data,
        "forecast": {
            "forecastday": forecast_days
        },
        "alerts": {
            "alert": alerts_list
        }
    }
    return mock_data

def get_wind_direction_label(deg):
    """Convert wind degrees to compass direction."""
    if deg is None:
        return "N/A"
    directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    idx = int((deg + 11.25) / 22.5) % 16
    return directions[idx]

def calculate_epa_index(aqi_val):
    """Map US AQI scale (0-500) to EPA levels (1-6)."""
    if aqi_val <= 50:
        return 1
    elif aqi_val <= 100:
        return 2
    elif aqi_val <= 150:
        return 3
    elif aqi_val <= 200:
        return 4
    elif aqi_val <= 300:
        return 5
    else:
        return 6

def format_iso_to_ampm(iso_str):
    """Convert ISO timestamp string to AM/PM formatting."""
    try:
        parsed = datetime.datetime.fromisoformat(iso_str)
        return parsed.strftime("%I:%M %p")
    except Exception:
        if "T" in iso_str:
            return iso_str.split("T")[-1]
        return iso_str

def map_wmo_code(code, is_day=1):
    """
    Map WMO weather codes to WeatherAPI condition codes, descriptions, and emojis.
    WeatherAPI condition codes: Sunny=1000, Partly cloudy=1003, Cloudy=1006, Overcast=1009, Mist/Fog=1030/1135,
    Light drizzle/rain=1153/1183, Moderate/Heavy rain=1189/1195, Snow=1213/1219/1225, Thunderstorm=1087.
    """
    wmo_map = {
        0: ("Sunny" if is_day else "Clear", 1000, "☀️" if is_day else "🌙"),
        1: ("Mainly clear", 1003, "🌤️" if is_day else "☁️🌙"),
        2: ("Partly cloudy", 1003, "⛅" if is_day else "☁️🌙"),
        3: ("Overcast", 1009, "☁️"),
        45: ("Fog", 1135, "🌫️"),
        48: ("Depositing rime fog", 1135, "🌫️"),
        51: ("Light drizzle", 1153, "🌧️"),
        53: ("Moderate drizzle", 1153, "🌧️"),
        55: ("Dense drizzle", 1153, "🌧️"),
        56: ("Light freezing drizzle", 1153, "🌧️"),
        57: ("Dense freezing drizzle", 1153, "🌧️"),
        61: ("Slight rain", 1183, "🌧️"),
        63: ("Moderate rain", 1189, "🌧️"),
        65: ("Heavy rain", 1195, "🌧️"),
        66: ("Light freezing rain", 1189, "🌧️"),
        67: ("Heavy freezing rain", 1195, "🌧️"),
        71: ("Slight snow", 1213, "❄️"),
        73: ("Moderate snow", 1219, "❄️"),
        75: ("Heavy snow", 1225, "❄️"),
        77: ("Snow grains", 1225, "❄️"),
        80: ("Slight rain showers", 1183, "🌧️"),
        81: ("Moderate rain showers", 1189, "🌧️"),
        82: ("Violent rain showers", 1195, "🌧️"),
        85: ("Slight snow showers", 1213, "❄️"),
        86: ("Heavy snow showers", 1225, "❄️"),
        95: ("Thunderstorm", 1087, "⛈️"),
        96: ("Thunderstorm with slight hail", 1087, "⛈️"),
        99: ("Thunderstorm with heavy hail", 1087, "⛈️")
    }
    return wmo_map.get(code, ("Sunny" if is_day else "Clear", 1000, "☀️" if is_day else "🌙"))

def geocode_city(city):
    """Geocodes city name to latitude/longitude using Open-Meteo free geocoding API."""
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city.strip(),
        "count": 1,
        "language": "en",
        "format": "json"
    }
    try:
        response = requests.get(url, params=params, timeout=8)
        if response.status_code == 200:
            data = response.json()
            results = data.get("results")
            if results and len(results) > 0:
                return results[0]
    except Exception:
        pass
    return None

def fetch_open_meteo_weather(city):
    """
    Fetches real-time weather and air quality using Open-Meteo keyless public APIs.
    Translates response schema to match WeatherAPI.com format.
    """
    geocode_info = geocode_city(city)
    if not geocode_info:
        raise ValueError(f"Location '{city}' not found.")
        
    lat = geocode_info.get("latitude")
    lon = geocode_info.get("longitude")
    name = geocode_info.get("name")
    country = geocode_info.get("country", "Unknown")
    region = geocode_info.get("admin1", "")
    timezone_id = geocode_info.get("timezone", "UTC")
    
    # 1. Fetch Forecast & Hourly Trends
    forecast_url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,pressure_msl,wind_speed_10m,wind_direction_10m,uv_index,cloud_cover",
        "hourly": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,uv_index",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max,precipitation_probability_max",
        "timezone": timezone_id
    }
    
    weather_resp = requests.get(forecast_url, params=params, timeout=10)
    if weather_resp.status_code != 200:
        raise ConnectionError("Failed to fetch weather from Open-Meteo API.")
    w_data = weather_resp.json()
    
    # 2. Fetch Air Quality
    aqi_url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    aqi_params = {
        "latitude": lat,
        "longitude": lon,
        "current": "us_aqi,pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone",
        "timezone": timezone_id
    }
    aq_data = {}
    try:
        aqi_resp = requests.get(aqi_url, params=aqi_params, timeout=8)
        if aqi_resp.status_code == 200:
            aq_data = aqi_resp.json().get("current", {})
    except Exception:
        pass
        
    curr_weather = w_data.get("current", {})
    wmo_desc, weather_api_code, emoji = map_wmo_code(curr_weather.get("weather_code", 0), curr_weather.get("is_day", 1))
    
    # Format timezone local time
    localtime_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    try:
        import zoneinfo
        tz = zoneinfo.ZoneInfo(timezone_id)
        localtime_str = datetime.datetime.now(tz).strftime("%Y-%m-%d %H:%M")
    except Exception:
        pass
        
    # EPA calculation
    epa_idx = calculate_epa_index(aq_data.get("us_aqi", 0))
    
    current_translated = {
        "temp_c": curr_weather.get("temperature_2m", 0.0),
        "temp_f": curr_weather.get("temperature_2m", 0.0) * 9/5 + 32,
        "feelslike_c": curr_weather.get("apparent_temperature", 0.0),
        "feelslike_f": curr_weather.get("apparent_temperature", 0.0) * 9/5 + 32,
        "is_day": curr_weather.get("is_day", 1),
        "condition": {
            "text": wmo_desc,
            "icon": f"//cdn.weatherapi.com/weather/64x64/{'day' if curr_weather.get('is_day') else 'night'}/{weather_api_code}.png",
            "code": weather_api_code
        },
        "wind_kph": curr_weather.get("wind_speed_10m", 0.0),
        "wind_mph": curr_weather.get("wind_speed_10m", 0.0) * 0.621371,
        "wind_degree": curr_weather.get("wind_direction_10m", 0),
        "wind_dir": get_wind_direction_label(curr_weather.get("wind_direction_10m")),
        "pressure_mb": curr_weather.get("pressure_msl", 1013),
        "pressure_in": curr_weather.get("pressure_msl", 1013) * 0.02953,
        "humidity": curr_weather.get("relative_humidity_2m", 50),
        "cloud": curr_weather.get("cloud_cover", 0),
        "vis_km": 10.0,
        "vis_miles": 6.2,
        "uv": curr_weather.get("uv_index", 0.0),
        "air_quality": {
            "co": aq_data.get("carbon_monoxide", 0.0),
            "no2": aq_data.get("nitrogen_dioxide", 0.0),
            "o3": aq_data.get("ozone", 0.0),
            "so2": aq_data.get("sulphur_dioxide", 0.0),
            "pm2_5": aq_data.get("pm2_5", 0.0),
            "pm10": aq_data.get("pm10", 0.0),
            "us-epa-index": epa_idx,
            "gb-defra-index": epa_idx
        }
    }
    
    daily = w_data.get("daily", {})
    hourly = w_data.get("hourly", {})
    forecast_days = []
    
    num_days = len(daily.get("time", []))
    for i in range(num_days):
        f_date = daily["time"][i]
        day_wmo_desc, day_weather_code, day_emoji = map_wmo_code(daily["weather_code"][i], 1)
        
        # Build hourly items for this day
        day_hours = []
        for j in range(len(hourly.get("time", []))):
            h_time_str = hourly["time"][j]
            if h_time_str.startswith(f_date):
                h_iso_str = h_time_str.replace("T", " ")
                h_val = int(h_time_str.split("T")[-1].split(":")[0])
                h_is_day = 1 if 6 <= h_val <= 18 else 0
                h_wmo_desc, h_weather_code, h_emoji = map_wmo_code(hourly["weather_code"][j], h_is_day)
                
                day_hours.append({
                    "time": h_iso_str,
                    "time_epoch": int(time.mktime(datetime.datetime.fromisoformat(h_time_str).timetuple())),
                    "temp_c": hourly["temperature_2m"][j],
                    "temp_f": hourly["temperature_2m"][j] * 9/5 + 32,
                    "feelslike_c": hourly["apparent_temperature"][j],
                    "feelslike_f": hourly["apparent_temperature"][j] * 9/5 + 32,
                    "condition": {
                        "text": h_wmo_desc,
                        "icon": f"//cdn.weatherapi.com/weather/64x64/{'day' if h_is_day else 'night'}/{h_weather_code}.png",
                        "code": h_weather_code
                    },
                    "wind_kph": hourly["wind_speed_10m"][j],
                    "wind_mph": hourly["wind_speed_10m"][j] * 0.621371,
                    "humidity": hourly["relative_humidity_2m"][j],
                    "pressure_mb": curr_weather.get("pressure_msl", 1013),
                    "cloud": curr_weather.get("cloud_cover", 0),
                    "chance_of_rain": daily["precipitation_probability_max"][i],
                    "will_it_rain": 1 if daily["precipitation_probability_max"][i] > 50 else 0,
                    "chance_of_snow": 0,
                    "will_it_snow": 0,
                    "vis_km": 10.0,
                    "uv": hourly["uv_index"][j]
                })
                
        forecast_days.append({
            "date": f_date,
            "date_epoch": int(time.mktime(datetime.date.fromisoformat(f_date).timetuple())),
            "day": {
                "maxtemp_c": daily["temperature_2m_max"][i],
                "maxtemp_f": daily["temperature_2m_max"][i] * 9/5 + 32,
                "mintemp_c": daily["temperature_2m_min"][i],
                "mintemp_f": daily["temperature_2m_min"][i] * 9/5 + 32,
                "avgtemp_c": (daily["temperature_2m_max"][i] + daily["temperature_2m_min"][i]) / 2,
                "avgtemp_f": ((daily["temperature_2m_max"][i] + daily["temperature_2m_min"][i]) / 2) * 9/5 + 32,
                "maxwind_kph": 15.0,
                "avghumidity": curr_weather.get("relative_humidity_2m", 50),
                "totalprecip_mm": 0.0,
                "condition": {
                    "text": day_wmo_desc,
                    "icon": f"//cdn.weatherapi.com/weather/64x64/day/{day_weather_code}.png",
                    "code": day_weather_code
                },
                "uv": daily["uv_index_max"][i],
                "air_quality": {
                    "us-epa-index": epa_idx
                }
            },
            "astro": {
                "sunrise": format_iso_to_ampm(daily["sunrise"][i]),
                "sunset": format_iso_to_ampm(daily["sunset"][i]),
                "moonrise": "09:00 PM",
                "moonset": "07:00 AM",
                "moon_phase": "Waxing Gibbous",
                "moon_illumination": "80"
            },
            "hour": day_hours
        })
        
    translated_data = {
        "location": {
            "name": name,
            "region": region,
            "country": country,
            "lat": lat,
            "lon": lon,
            "tz_id": timezone_id,
            "localtime": localtime_str,
            "localtime_epoch": int(time.time())
        },
        "current": current_translated,
        "forecast": {
            "forecastday": forecast_days
        },
        "alerts": {
            "alert": []
        },
        "datasource": "Open-Meteo"
    }
    return translated_data

def map_owm_to_weatherapi_code(owm_id):
    """
    Map OpenWeatherMap weather condition IDs to WeatherAPI condition codes and texts.
    """
    if owm_id == 800:
        return 1000, "Sunny"
    elif owm_id in [801, 802]:
        return 1003, "Partly cloudy"
    elif owm_id == 803:
        return 1006, "Cloudy"
    elif owm_id == 804:
        return 1009, "Overcast"
    elif 500 <= owm_id <= 504 or 520 <= owm_id <= 522:
        return 1189, "Moderate rain"
    elif 502 <= owm_id <= 504 or owm_id == 522:
        return 1195, "Heavy rain"
    elif owm_id == 511:
        return 1189, "Freezing rain"
    elif 300 <= owm_id <= 321:
        return 1153, "Light drizzle"
    elif 200 <= owm_id <= 232:
        return 1087, "Thunderstorm"
    elif 600 <= owm_id <= 622:
        return 1219, "Moderate snow"
    elif 701 <= owm_id <= 781:
        return 1135, "Mist"
    return 1000, "Sunny"

def fetch_owm_weather(city, api_key):
    """
    Fetches real-time weather, 5-day forecast, and air pollution from OpenWeatherMap.
    Translates schema to match WeatherAPI.com format.
    """
    # 1. Get Current weather (and lat/lon coordinates)
    curr_url = "https://api.openweathermap.org/data/2.5/weather"
    params_curr = {
        "q": city.strip(),
        "appid": api_key.strip(),
        "units": "metric"
    }
    
    response = requests.get(curr_url, params=params_curr, timeout=10)
    if response.status_code == 401 or response.status_code == 403:
        raise ValueError("API Error: Invalid or expired OpenWeatherMap API Key.")
    elif response.status_code == 404:
        raise ValueError(f"Location '{city}' not found.")
    elif response.status_code != 200:
        raise ConnectionError(f"OpenWeatherMap query failed (HTTP {response.status_code}).")
        
    data_curr = response.json()
    lat = data_curr["coord"]["lat"]
    lon = data_curr["coord"]["lon"]
    name = data_curr["name"]
    country = data_curr["sys"]["country"]
    
    # 2. Get 5-Day / 3-Hour Forecast
    fc_url = "https://api.openweathermap.org/data/2.5/forecast"
    params_fc = {
        "lat": lat,
        "lon": lon,
        "appid": api_key.strip(),
        "units": "metric"
    }
    resp_fc = requests.get(fc_url, params=params_fc, timeout=10)
    if resp_fc.status_code != 200:
        raise ConnectionError("Failed to fetch forecast from OpenWeatherMap.")
    data_fc = resp_fc.json()
    
    # 3. Get Air Pollution
    aqi_url = "https://api.openweathermap.org/data/2.5/air_pollution"
    params_aqi = {
        "lat": lat,
        "lon": lon,
        "appid": api_key.strip()
    }
    aq_data = {}
    try:
        resp_aqi = requests.get(aqi_url, params=params_aqi, timeout=8)
        if resp_aqi.status_code == 200:
            aq_data = resp_aqi.json().get("list", [{}])[0]
    except Exception:
        pass
        
    # Translate Current weather
    owm_weather = data_curr["weather"][0]
    w_code, w_desc = map_owm_to_weatherapi_code(owm_weather["id"])
    
    timezone_offset_seconds = data_curr.get("timezone", 0)
    utc_time = datetime.datetime.now(datetime.timezone.utc)
    local_time_dt = utc_time + datetime.timedelta(seconds=timezone_offset_seconds)
    localtime_str = local_time_dt.strftime("%Y-%m-%d %H:%M")
    
    owm_aqi = aq_data.get("main", {}).get("aqi", 1)
    aq_comp = aq_data.get("components", {})
    
    sunrise_dt = datetime.datetime.fromtimestamp(data_curr["sys"]["sunrise"], datetime.timezone.utc) + datetime.timedelta(seconds=timezone_offset_seconds)
    sunset_dt = datetime.datetime.fromtimestamp(data_curr["sys"]["sunset"], datetime.timezone.utc) + datetime.timedelta(seconds=timezone_offset_seconds)
    
    current_translated = {
        "temp_c": data_curr["main"]["temp"],
        "temp_f": data_curr["main"]["temp"] * 9/5 + 32,
        "feelslike_c": data_curr["main"].get("feels_like", data_curr["main"]["temp"]),
        "feelslike_f": data_curr["main"].get("feels_like", data_curr["main"]["temp"]) * 9/5 + 32,
        "is_day": 1 if data_curr["sys"]["sunrise"] <= data_curr["dt"] <= data_curr["sys"]["sunset"] else 0,
        "condition": {
            "text": w_desc,
            "icon": f"//cdn.weatherapi.com/weather/64x64/{'day' if data_curr['sys']['sunrise'] <= data_curr['dt'] <= data_curr['sys']['sunset'] else 'night'}/{w_code}.png",
            "code": w_code
        },
        "wind_kph": data_curr["wind"]["speed"] * 3.6,
        "wind_mph": data_curr["wind"]["speed"] * 2.23694,
        "wind_degree": data_curr["wind"].get("deg", 0),
        "wind_dir": get_wind_direction_label(data_curr["wind"].get("deg")),
        "pressure_mb": data_curr["main"]["pressure"],
        "pressure_in": data_curr["main"]["pressure"] * 0.02953,
        "humidity": data_curr["main"]["humidity"],
        "cloud": data_curr.get("clouds", {}).get("all", 0),
        "vis_km": data_curr.get("visibility", 10000) / 1000.0,
        "vis_miles": (data_curr.get("visibility", 10000) / 1000.0) * 0.621371,
        "uv": 3.0,
        "air_quality": {
            "co": aq_comp.get("co", 0.0),
            "no2": aq_comp.get("no2", 0.0),
            "o3": aq_comp.get("o3", 0.0),
            "so2": aq_comp.get("so2", 0.0),
            "pm2_5": aq_comp.get("pm2_5", 0.0),
            "pm10": aq_comp.get("pm10", 0.0),
            "us-epa-index": owm_aqi,
            "gb-defra-index": owm_aqi
        }
    }
    
    # Group forecast entries by date
    fc_list = data_fc.get("list", [])
    grouped_by_date = {}
    for item in fc_list:
        dt_txt = item["dt_txt"]
        date_str = dt_txt.split(" ")[0]
        if date_str not in grouped_by_date:
            grouped_by_date[date_str] = []
        grouped_by_date[date_str].append(item)
        
    forecast_days = []
    for date_str, items in grouped_by_date.items():
        temps = [x["main"]["temp"] for x in items]
        max_t = max(temps)
        min_t = min(temps)
        avg_hum = sum([x["main"]["humidity"] for x in items]) / len(items)
        
        mid_idx = len(items) // 2
        mid_item = items[mid_idx]
        day_wcode, day_wdesc = map_owm_to_weatherapi_code(mid_item["weather"][0]["id"])
        
        h_items = []
        for h_item in items:
            h_dt_txt = h_item["dt_txt"]
            h_val = int(h_dt_txt.split(" ")[1].split(":")[0])
            h_is_day = 1 if 6 <= h_val <= 18 else 0
            h_wcode, h_wdesc = map_owm_to_weatherapi_code(h_item["weather"][0]["id"])
            
            h_items.append({
                "time": h_dt_txt[:-3],
                "time_epoch": h_item["dt"],
                "temp_c": h_item["main"]["temp"],
                "temp_f": h_item["main"]["temp"] * 9/5 + 32,
                "feelslike_c": h_item["main"].get("feels_like", h_item["main"]["temp"]),
                "feelslike_f": h_item["main"].get("feels_like", h_item["main"]["temp"]) * 9/5 + 32,
                "condition": {
                    "text": h_wdesc,
                    "icon": f"//cdn.weatherapi.com/weather/64x64/{'day' if h_is_day else 'night'}/{h_wcode}.png",
                    "code": h_wcode
                },
                "wind_kph": h_item["wind"]["speed"] * 3.6,
                "wind_mph": h_item["wind"]["speed"] * 2.23694,
                "humidity": h_item["main"]["humidity"],
                "pressure_mb": h_item["main"]["pressure"],
                "cloud": h_item.get("clouds", {}).get("all", 0),
                "chance_of_rain": int(h_item.get("pop", 0) * 100),
                "will_it_rain": 1 if h_item.get("pop", 0) > 0.5 else 0,
                "chance_of_snow": 0,
                "will_it_snow": 0,
                "vis_km": h_item.get("visibility", 10000) / 1000.0,
                "uv": 3.0
            })
            
        forecast_days.append({
            "date": date_str,
            "date_epoch": items[0]["dt"],
            "day": {
                "maxtemp_c": max_t,
                "maxtemp_f": max_t * 9/5 + 32,
                "mintemp_c": min_t,
                "mintemp_f": min_t * 9/5 + 32,
                "avgtemp_c": (max_t + min_t) / 2,
                "avgtemp_f": ((max_t + min_t) / 2) * 9/5 + 32,
                "maxwind_kph": max([x["wind"]["speed"] * 3.6 for x in items]),
                "avghumidity": int(avg_hum),
                "totalprecip_mm": 0.0,
                "condition": {
                    "text": day_wdesc,
                    "icon": f"//cdn.weatherapi.com/weather/64x64/day/{day_wcode}.png",
                    "code": day_wcode
                },
                "uv": 3.0,
                "air_quality": {
                    "us-epa-index": owm_aqi
                }
            },
            "astro": {
                "sunrise": sunrise_dt.strftime("%I:%M %p"),
                "sunset": sunset_dt.strftime("%I:%M %p"),
                "moonrise": "09:00 PM",
                "moonset": "07:00 AM",
                "moon_phase": "Waxing Gibbous",
                "moon_illumination": "80"
            },
            "hour": h_items
        })
        
    translated_data = {
        "location": {
            "name": name,
            "region": "",
            "country": country,
            "lat": lat,
            "lon": lon,
            "tz_id": "UTC",
            "localtime": localtime_str,
            "localtime_epoch": data_curr["dt"]
        },
        "current": current_translated,
        "forecast": {
            "forecastday": forecast_days
        },
        "alerts": {
            "alert": []
        },
        "datasource": "OpenWeatherMap"
    }
    return translated_data

def math_diurnal(hour):
    # Returns diurnal temperature offsets (h=14 warmest, h=5 coldest)
    import math
    return 4.0 * math.cos((hour - 14) * math.pi / 12)

def fetch_weather_data(city, api_key=None):
    """
    Fetches weather data for a city.
    Uses WeatherAPI.com (if clean_key is length 31) or OpenWeatherMap (if clean_key is length 32).
    If no key is configured, uses Open-Meteo for free live weather.
    """
    if not city or not city.strip():
        raise ValueError("City name cannot be empty.")
        
    clean_key = api_key.strip().replace('"', '').replace("'", "") if api_key else ""
    
    # 1. No key -> Open-Meteo
    if not clean_key or clean_key in ["", "YOUR_WEATHER_API_KEY_HERE", "None", "NoneKey"]:
        try:
            return fetch_open_meteo_weather(city)
        except Exception:
            return generate_mock_weather(city)
            
    # 2. Key of length 32 -> OpenWeatherMap
    if len(clean_key) == 32:
        try:
            return fetch_owm_weather(city, clean_key)
        except Exception as e:
            # Fallback to Open-Meteo
            try:
                return fetch_open_meteo_weather(city)
            except Exception:
                raise e
                
    # 3. Key of length 31 -> WeatherAPI
    url = "http://api.weatherapi.com/v1/forecast.json"
    params = {
        "key": clean_key,
        "q": city.strip(),
        "days": 7,
        "aqi": "yes",
        "alerts": "yes"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            data["datasource"] = "WeatherAPI"
            return data
        elif response.status_code == 400:
            data = response.json()
            err_msg = data.get("error", {}).get("message", "Location not found.")
            raise ValueError(f"API Error: {err_msg}")
        elif response.status_code == 401 or response.status_code == 403:
            raise ValueError("API Error: Invalid or expired WeatherAPI Key.")
        else:
            raise ConnectionError(f"Failed to connect to weather service (HTTP {response.status_code}).")
            
    except requests.exceptions.Timeout:
        raise ConnectionError("Connection timed out. Please check your network or try again.")
    except requests.exceptions.RequestException as e:
        try:
            return fetch_open_meteo_weather(city)
        except Exception:
            raise ConnectionError(f"Network error: Unable to contact weather service. ({str(e)})")
