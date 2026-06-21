import streamlit as st
import random

def inject_custom_css():
    """
    Injects custom CSS to style the Streamlit app.
    Implements premium glassmorphism, responsive cards, modern fonts,
    custom sidebar design, and hover micro-animations.
    """
    css = """
    <style>
    /* Import modern Google font */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Global glassmorphism variables */
    :root {
        --glass-bg: rgba(255, 255, 255, 0.06);
        --glass-bg-hover: rgba(255, 255, 255, 0.12);
        --glass-border: rgba(255, 255, 255, 0.08);
        --glass-shadow: rgba(0, 0, 0, 0.25);
        --glass-text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    /* Glassmorphic Cards */
    .glass-card {
        background: var(--glass-bg);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 var(--glass-shadow);
        transition: transform 0.3s cubic-bezier(0.25, 0.8, 0.25, 1), background-color 0.3s ease, box-shadow 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-4px);
        background: var(--glass-bg-hover);
        box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.35);
    }
    
    /* Clean metric card styles */
    .metric-title {
        font-size: 0.9rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        opacity: 0.75;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 4px;
        text-shadow: var(--glass-text-shadow);
    }
    
    .metric-subtext {
        font-size: 0.8rem;
        opacity: 0.65;
        font-weight: 400;
    }
    
    /* Main Hero Banner with gradient text */
    .hero-container {
        padding: 40px;
        border-radius: 24px;
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.08) 0%, rgba(255, 255, 255, 0.02) 100%);
        border: 1px solid var(--glass-border);
        backdrop-filter: blur(20px);
        box-shadow: 0 10px 40px 0 var(--glass-shadow);
        text-align: center;
        margin-bottom: 30px;
    }
    
    .hero-city {
        font-size: 2.8rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin-bottom: 5px;
        text-shadow: 0 2px 10px rgba(0,0,0,0.3);
    }
    
    .hero-temp {
        font-size: 6rem;
        font-weight: 800;
        line-height: 1;
        margin: 20px 0;
        background: linear-gradient(180deg, #ffffff 30%, #e2e8f0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 5px 25px rgba(0,0,0,0.25);
    }
    
    .hero-condition {
        font-size: 1.4rem;
        font-weight: 600;
        letter-spacing: 0.02em;
        text-transform: capitalize;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        margin-top: 10px;
    }
    
    /* AQI Badge styling */
    .aqi-container {
        border-radius: 12px;
        padding: 12px 16px;
        margin-top: 10px;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-weight: 600;
        font-size: 0.95rem;
    }
    
    .aqi-good { background: rgba(34, 197, 94, 0.2); border: 1px solid rgb(34, 197, 94); color: #4ade80; }
    .aqi-moderate { background: rgba(234, 179, 8, 0.2); border: 1px solid rgb(234, 179, 8); color: #fef08a; }
    .aqi-sensitive { background: rgba(249, 115, 22, 0.2); border: 1px solid rgb(249, 115, 22); color: #ffedd5; }
    .aqi-unhealthy { background: rgba(239, 68, 68, 0.2); border: 1px solid rgb(239, 68, 68); color: #fca5a5; }
    .aqi-hazardous { background: rgba(168, 85, 247, 0.2); border: 1px solid rgb(168, 85, 247); color: #e9d5ff; }
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: rgba(0,0,0,0.1);
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(255,255,255,0.15);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255,255,255,0.3);
    }
    
    /* Form inputs and buttons styling */
    div[data-baseweb="input"] {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        color: white !important;
        transition: all 0.3s;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #00f2fe !important;
        box-shadow: 0 0 10px rgba(0, 242, 254, 0.2) !important;
    }
    button[kind="secondaryFormSubmit"], button[kind="primary"] {
        border-radius: 12px !important;
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%) !important;
        color: white !important;
        border: none !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(0, 242, 254, 0.3) !important;
        transition: all 0.3s !important;
    }
    button[kind="secondaryFormSubmit"]:hover, button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(0, 242, 254, 0.5) !important;
    }
    
    /* Alert cards */
    .alert-card {
        background: rgba(239, 68, 68, 0.12);
        border: 1px solid rgba(239, 68, 68, 0.4);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 20px;
        animation: pulse-border 2s infinite alternate;
    }
    
    @keyframes pulse-border {
        0% { border-color: rgba(239, 68, 68, 0.3); }
        100% { border-color: rgba(239, 68, 68, 0.8); }
    }
    
    /* Hourly card items in horizontal layout */
    .hourly-container {
        display: flex;
        overflow-x: auto;
        gap: 15px;
        padding: 10px 0;
        scroll-snap-type: x mandatory;
    }
    .hourly-item {
        flex: 0 0 100px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 12px 6px;
        text-align: center;
        scroll-snap-align: start;
        transition: transform 0.2s;
    }
    .hourly-item:hover {
        transform: scale(1.05);
        background: rgba(255, 255, 255, 0.1);
        border-color: rgba(255, 255, 255, 0.15);
    }
    .hourly-time {
        font-size: 0.85rem;
        font-weight: 500;
        margin-bottom: 5px;
        opacity: 0.8;
    }
    .hourly-temp {
        font-size: 1.15rem;
        font-weight: 700;
        margin: 5px 0;
    }
    .hourly-humidity {
        font-size: 0.75rem;
        opacity: 0.6;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 2px;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def get_weather_theme(condition_code, is_day=1):
    """
    Determines background gradient, weather emojis, icons, and animation overlays
    based on WeatherAPI condition code and day/night state.
    """
    # Standardize codes to broad weather types
    # Sunny/Clear
    if condition_code == 1000:
        if is_day:
            return {
                "type": "sunny",
                "emoji": "☀️",
                "gradient": "linear-gradient(135deg, #0284c7 0%, #0ea5e9 40%, #00f2fe 100%)",
                "animation": get_sun_glow_animation()
            }
        else:
            return {
                "type": "night",
                "emoji": "🌙",
                "gradient": "linear-gradient(135deg, #020617 0%, #0f172a 60%, #1e293b 100%)",
                "animation": get_starry_night_animation()
            }
            
    # Partly Cloudy
    elif condition_code == 1003:
        if is_day:
            return {
                "type": "partly_cloudy",
                "emoji": "⛅",
                "gradient": "linear-gradient(135deg, #0f172a 0%, #0369a1 50%, #38bdf8 100%)",
                "animation": get_cloud_animation(speed=40, count=3)
            }
        else:
            return {
                "type": "night_cloudy",
                "emoji": "☁️🌙",
                "gradient": "linear-gradient(135deg, #020617 0%, #0f172a 70%, #334155 100%)",
                "animation": get_starry_night_animation(cloudy=True)
            }
            
    # Cloudy / Overcast / Mist / Fog
    elif condition_code in [1006, 1009, 1030, 1135, 1147]:
        return {
            "type": "cloudy",
            "emoji": "☁️",
            "gradient": "linear-gradient(135deg, #1e293b 0%, #334155 50%, #475569 100%)",
            "animation": get_cloud_animation(speed=20, count=6)
        }
        
    # Rain / Drizzle / Shower
    elif condition_code in [1063, 1150, 1153, 1180, 1183, 1186, 1189, 1192, 1195, 1240, 1243, 1246]:
        return {
            "type": "rainy",
            "emoji": "🌧️",
            "gradient": "linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #2e3b4e 100%)",
            "animation": get_rain_animation()
        }
        
    # Thunderstorm
    elif condition_code in [1087, 1273, 1276, 1279, 1282]:
        return {
            "type": "thunderstorm",
            "emoji": "⛈️",
            "gradient": "linear-gradient(135deg, #050510 0%, #0f172a 70%, #1d1d35 100%)",
            "animation": get_rain_animation(storm=True)
        }
        
    # Snow / Ice / Sleet
    elif condition_code in [1066, 1069, 1072, 1114, 1117, 1210, 1213, 1216, 1219, 1222, 1225, 1255, 1258]:
        return {
            "type": "snow",
            "emoji": "❄️",
            "gradient": "linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #cbd5e1 100%)",
            "animation": get_snow_animation()
        }
        
    # Default fallback
    return {
        "type": "default",
        "emoji": "🌤️",
        "gradient": "linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%)",
        "animation": ""
    }

def apply_background_and_animation(theme_dict):
    """
    Applies the full page background gradient and attaches weather animation overlays.
    """
    gradient_css = f"""
    <style>
    div[data-testid="stAppViewContainer"] {{
        background: {theme_dict['gradient']} !important;
        background-attachment: fixed !important;
    }}
    div[data-testid="stSidebar"] {{
        background: rgba(15, 23, 42, 0.75) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
        backdrop-filter: blur(20px);
    }}
    </style>
    """
    st.markdown(gradient_css, unsafe_allow_html=True)
    if theme_dict["animation"]:
        st.markdown(theme_dict["animation"], unsafe_allow_html=True)

# CSS/HTML Animation Builders

def get_rain_animation(storm=False):
    num_drops = 75 if storm else 45
    drops = []
    for _ in range(num_drops):
        left = random.randint(0, 100)
        top = random.randint(-120, -20)
        delay = round(random.uniform(0, 2), 2)
        dur = round(random.uniform(0.6, 1.2), 2)
        drops.append(f'<div class="drop" style="left:{left}%; top:{top}px; animation-delay:{delay}s; animation-duration:{dur}s"></div>')
        
    storm_flash = ""
    if storm:
        storm_flash = """
        @keyframes flash {
            0%, 95%, 98%, 100% { background: transparent; }
            96%, 97% { background: rgba(255,255,255,0.15); }
        }
        .flash-overlay {
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            z-index: -2; pointer-events: none;
            animation: flash 8s infinite;
        }
        """
        
    html = f"""
    <style>
    @keyframes rain {{
        0% {{ transform: translateY(0px) rotate(15deg); }}
        100% {{ transform: translateY(105vh) rotate(15deg); }}
    }}
    .rain-container {{
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        z-index: -1; pointer-events: none; overflow: hidden;
    }}
    .drop {{
        position: absolute;
        background: linear-gradient(transparent, #60a5fa);
        width: 1.5px;
        height: 60px;
        opacity: 0.55;
        animation: rain 1s linear infinite;
    }}
    {storm_flash}
    </style>
    <div class="rain-container">
        {"".join(drops)}
    </div>
    {"<div class='flash-overlay'></div>" if storm else ""}
    """
    return html

def get_snow_animation():
    num_flakes = 50
    flakes = []
    for _ in range(num_flakes):
        left = random.randint(0, 100)
        size = random.randint(2, 6)
        delay = round(random.uniform(0, 6), 2)
        dur = round(random.uniform(4, 9), 2)
        opacity = round(random.uniform(0.3, 0.8), 2)
        flakes.append(f'<div class="flake" style="left:{left}%; width:{size}px; height:{size}px; animation-delay:{delay}s; animation-duration:{dur}s; opacity:{opacity}"></div>')
        
    html = f"""
    <style>
    @keyframes snow {{
        0% {{ transform: translateY(-20px) translateX(0px); }}
        50% {{ transform: translateY(50vh) translateX(25px); }}
        100% {{ transform: translateY(105vh) translateX(-10px); }}
    }}
    .snow-container {{
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        z-index: -1; pointer-events: none; overflow: hidden;
    }}
    .flake {{
        position: absolute;
        top: -20px;
        background: #ffffff;
        border-radius: 50%;
        animation: snow 6s linear infinite;
    }}
    </style>
    <div class="snow-container">
        {"".join(flakes)}
    </div>
    """
    return html

def get_cloud_animation(speed=30, count=4):
    clouds = []
    for i in range(count):
        top = random.randint(5, 30)
        scale = round(random.uniform(0.6, 1.3), 1)
        dur = int(speed * random.uniform(0.8, 1.4))
        delay = -random.randint(0, dur) # Pre-offset so clouds start mid-screen
        opacity = round(random.uniform(0.12, 0.25), 2)
        clouds.append(f'<div class="cloud" style="top:{top}%; transform: scale({scale}); animation-duration:{dur}s; animation-delay:{delay}s; opacity:{opacity}">☁️</div>')
        
    html = f"""
    <style>
    @keyframes float-cloud {{
        0% {{ left: -250px; }}
        100% {{ left: 100%; }}
    }}
    .cloud-container {{
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        z-index: -1; pointer-events: none; overflow: hidden;
    }}
    .cloud {{
        position: absolute;
        font-size: 150px;
        color: #e2e8f0;
        animation: float-cloud 40s linear infinite;
        filter: blur(8px);
    }}
    </style>
    <div class="cloud-container">
        {"".join(clouds)}
    </div>
    """
    return html

def get_starry_night_animation(cloudy=False):
    num_stars = 25 if cloudy else 60
    stars = []
    for _ in range(num_stars):
        left = random.randint(0, 100)
        top = random.randint(0, 80)
        size = random.randint(1, 3)
        dur = round(random.uniform(1.5, 4.0), 2)
        delay = round(random.uniform(0, 3.0), 2)
        stars.append(f'<div class="star" style="left:{left}%; top:{top}%; width:{size}px; height:{size}px; animation-duration:{dur}s; animation-delay:{delay}s;"></div>')
        
    clouds_html = ""
    if cloudy:
        clouds_html = get_cloud_animation(speed=50, count=2)
        
    html = f"""
    <style>
    @keyframes twinkle {{
        0%, 100% {{ opacity: 0.15; }}
        50% {{ opacity: 0.95; }}
    }}
    .stars-container {{
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        z-index: -1; pointer-events: none; overflow: hidden;
    }}
    .star {{
        position: absolute;
        background: #ffffff;
        border-radius: 50%;
        box-shadow: 0 0 5px #ffffff;
        animation: twinkle 3s infinite ease-in-out;
    }}
    </style>
    <div class="stars-container">
        {"".join(stars)}
    </div>
    {clouds_html}
    """
    return html

def get_sun_glow_animation():
    html = """
    <style>
    @keyframes pulse-glow {
        0% { transform: scale(1); opacity: 0.15; }
        100% { transform: scale(1.15); opacity: 0.35; }
    }
    .sun-glow {
        position: fixed;
        top: -150px;
        right: -150px;
        width: 600px;
        height: 600px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(253,224,71,0.4) 0%, rgba(253,186,116,0.1) 50%, rgba(255,255,255,0) 70%);
        filter: blur(30px);
        z-index: -1;
        pointer-events: none;
        animation: pulse-glow 6s infinite alternate ease-in-out;
    }
    </style>
    <div class="sun-glow"></div>
    """
    return html

# Component Generators

def render_metric_card(title, value, emoji, subtext=""):
    """
    Generates a HTML glassmorphic metric card.
    """
    subtext_div = f'<div class="metric-subtext">{subtext}</div>' if subtext else ""
    card_html = f"""
    <div class="glass-card">
        <div class="metric-title">
            <span>{emoji}</span> {title}
        </div>
        <div class="metric-value">{value}</div>
        {subtext_div}
    </div>
    """
    return card_html

def render_aqi_badge(epa_index):
    """
    Generates a stylized Air Quality Index badge based on the US-EPA index.
    Index values: 1: Good, 2: Moderate, 3: Unhealthy for Sensitive, 4: Unhealthy, 5: Very Unhealthy, 6: Hazardous
    """
    aqi_scales = {
        1: ("Good", "aqi-good", "💚"),
        2: ("Moderate", "aqi-moderate", "💛"),
        3: ("Unhealthy (Sensitive)", "aqi-sensitive", "🧡"),
        4: ("Unhealthy", "aqi-unhealthy", "❤️"),
        5: ("Very Unhealthy", "aqi-unhealthy", "💜"),
        6: ("Hazardous", "aqi-hazardous", "💀")
    }
    
    label, css_class, emoji = aqi_scales.get(epa_index, ("Moderate", "aqi-moderate", "💛"))
    
    badge_html = f"""
    <div class="aqi-container {css_class}">
        <span>{emoji}</span> AQI Level {epa_index}: {label}
    </div>
    """
    return badge_html
