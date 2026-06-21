import streamlit as st
import pandas as pd
import datetime
import time
import plotly.graph_objects as go

# Import our helper modules
import weather_api
import ui_helpers
import pdf_generator

# Page Configuration
st.set_page_config(
    page_title="SkyFlow | Advanced Weather Hub",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State Variables
if 'city' not in st.session_state:
    st.session_state.city = ""
if 'favorites' not in st.session_state:
    st.session_state.favorites = ["London", "New York", "Tokyo", "Paris"]
if 'search_history' not in st.session_state:
    st.session_state.search_history = []
if 'temp_unit' not in st.session_state:
    st.session_state.temp_unit = "°C"
if 'custom_api_key' not in st.session_state:
    st.session_state.custom_api_key = ""
if 'detected_location' not in st.session_state:
    st.session_state.detected_location = False
if 'force_demo' not in st.session_state:
    st.session_state.force_demo = False

# Fetch default API Key from secrets.toml if available
secrets_key = ""
try:
    secrets_key = st.secrets.get("WEATHER_API_KEY", "")
except Exception:
    pass

# Determine active API Key
active_api_key = ""
if not st.session_state.force_demo:
    active_api_key = st.session_state.custom_api_key if st.session_state.custom_api_key else secrets_key

# Let's clean quotes, whitespace, and check for invalid placeholders
if active_api_key:
    active_api_key = active_api_key.strip().replace('"', '').replace("'", "")
    if active_api_key in ["YOUR_WEATHER_API_KEY_HERE", "389a9b3227e871bfb29d2d3d6f464f2e", "None", "NoneKey", ""]:
        active_api_key = ""

# Auto-detect location on first load if city is not set
if not st.session_state.city and not st.session_state.detected_location:
    with st.spinner("Detecting your location..."):
        lat_lon, detected_city = weather_api.get_location_by_ip()
        if lat_lon and detected_city:
            st.session_state.city = detected_city
            st.session_state.detected_location = True
            # Add to history
            if detected_city not in st.session_state.search_history:
                st.session_state.search_history.insert(0, detected_city)
        else:
            # Fallback to London if detection fails
            st.session_state.city = "London"
            st.session_state.detected_location = True

# Load custom CSS styles
ui_helpers.inject_custom_css()

# --- SIDEBAR IMPLEMENTATION ---
with st.sidebar:
    st.markdown("<h2 style='text-align: center; font-weight: 800; color: #00f2fe; margin-bottom: 20px;'>🌤️ SkyFlow</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 0.85rem; opacity: 0.7; margin-top:-15px;'>Premium Weather Suite</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Navigation Radio Buttons
    menu_selection = st.radio(
        "Navigation",
        ["Dashboard", "Compare Cities", "My Favorites & History", "Settings & Help"],
        index=0
    )
    
    st.markdown("---")
    
    # Quick controls
    st.markdown("### Quick Controls")
    
    # Unit Toggle
    unit_toggle = st.segmented_control(
        "Temperature Unit",
        options=["°C", "°F"],
        default=st.session_state.temp_unit,
        key="temp_unit_toggle"
    )
    if unit_toggle:
        st.session_state.temp_unit = unit_toggle
        
    st.markdown("---")
    
    # Status Indicators
    if active_api_key:
        if len(active_api_key) == 32:
            st.markdown(
                '<div style="border-radius: 8px; padding: 10px; background: rgba(34, 197, 94, 0.1); border: 1px solid rgb(34, 197, 94); text-align: center; font-size: 0.85rem; font-weight: 500; color: #4ade80;">'
                '🟢 Connected: Live (OpenWeatherMap)'
                '</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div style="border-radius: 8px; padding: 10px; background: rgba(34, 197, 94, 0.1); border: 1px solid rgb(34, 197, 94); text-align: center; font-size: 0.85rem; font-weight: 500; color: #4ade80;">'
                '🟢 Connected: Live (WeatherAPI)'
                '</div>',
                unsafe_allow_html=True
            )
    else:
        st.markdown(
            '<div style="border-radius: 8px; padding: 10px; background: rgba(34, 197, 94, 0.1); border: 1px solid rgb(34, 197, 94); text-align: center; font-size: 0.85rem; font-weight: 500; color: #4ade80;">'
            '🟢 Connected: Live (Open-Meteo)'
            '</div>',
            unsafe_allow_html=True
        )
        
    st.markdown("<br><p style='text-align: center; font-size: 0.75rem; opacity: 0.4;'>SkyFlow Weather v1.0.0<br>Powered by WeatherAPI</p>", unsafe_allow_html=True)


# --- MAIN PAGE VIEWS ---

def get_next_24_hours(weather_data):
    """Extract next 24 hours of data starting from local time epoch."""
    location = weather_data.get('location', {})
    localtime_epoch = location.get('localtime_epoch')
    if not localtime_epoch:
        localtime_epoch = time.time()
        
    forecast_days = weather_data.get('forecast', {}).get('forecastday', [])
    all_hours = []
    for day in forecast_days:
        all_hours.extend(day.get('hour', []))
        
    all_hours.sort(key=lambda x: x.get('time_epoch', 0))
    
    future_hours = []
    for hr in all_hours:
        # Include hours starting from 30 minutes in the past of the local time
        if hr.get('time_epoch', 0) >= (localtime_epoch - 1800):
            future_hours.append(hr)
            if len(future_hours) == 24:
                break
                
    if len(future_hours) < 24:
        future_hours = all_hours[:24]
        
    return future_hours

# VIEW 1: DASHBOARD
if menu_selection == "Dashboard":
    # Search and Geolocation Header
    col_search, col_gps = st.columns([5, 1])
    
    with col_search:
        with st.form(key="search_form", clear_on_submit=False):
            search_input = st.text_input(
                "Search City", 
                value=st.session_state.city, 
                placeholder="Enter city name (e.g. Paris, Tokyo, Mumbai)...",
                label_visibility="collapsed"
            )
            submit_search = st.form_submit_button("Search")
            
            if submit_search and search_input:
                st.session_state.city = search_input
                if search_input not in st.session_state.search_history:
                    st.session_state.search_history.insert(0, search_input)
                    # Limit history to 8 items
                    if len(st.session_state.search_history) > 8:
                        st.session_state.search_history.pop()
                st.rerun()

    with col_gps:
        detect_btn = st.button("📍 Geolocation", use_container_width=True)
        if detect_btn:
            with st.spinner("Detecting Location..."):
                lat_lon, detected_city = weather_api.get_location_by_ip()
                if lat_lon and detected_city:
                    st.session_state.city = detected_city
                    if detected_city not in st.session_state.search_history:
                        st.session_state.search_history.insert(0, detected_city)
                    st.toast(f"Detected: {detected_city}", icon="📍")
                    st.rerun()
                else:
                    st.error("Could not detect location.")

    # Fetch Weather Data
    try:
        with st.spinner("Loading Weather Dashboard..."):
            w_data = weather_api.fetch_weather_data(st.session_state.city, active_api_key)
            
        location = w_data.get('location', {})
        current = w_data.get('current', {})
        forecast_days = w_data.get('forecast', {}).get('forecastday', [])
        alerts = w_data.get('alerts', {}).get('alert', [])
        
        # Apply Backgrounds and Animations
        theme_dict = ui_helpers.get_weather_theme(current.get('condition', {}).get('code', 1000), current.get('is_day', 1))
        ui_helpers.apply_background_and_animation(theme_dict)
        
        # 1. Weather Alerts Section (if any)
        if alerts:
            for alert in alerts:
                with st.container():
                    st.markdown(
                        f'<div class="alert-card">'
                        f'<h4 style="margin:0 0 8px 0; color:#ef4444; font-weight:700;">🚨 Weather Alert: {alert.get("headline")}</h4>'
                        f'<p style="margin:0 0 10px 0; font-size:0.9rem; opacity:0.95;">{alert.get("desc")}</p>'
                        f'<p style="margin:0; font-size:0.8rem; font-weight:600; opacity:0.8;">Instruction: {alert.get("instruction")}</p>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                    
        # 2. Main Hero Banner
        c_name = location.get('name')
        c_country = location.get('country')
        temp_val = current.get('temp_f' if st.session_state.temp_unit == '°F' else 'temp_c')
        feels_val = current.get('feelslike_f' if st.session_state.temp_unit == '°F' else 'feelslike_c')
        cond_txt = current.get('condition', {}).get('text')
        cond_icon = current.get('condition', {}).get('icon')
        
        # Add a Favorite Toggle Button in the Hero section
        is_fav = c_name in st.session_state.favorites or f"{c_name}, {c_country}" in st.session_state.favorites
        fav_icon = "⭐" if is_fav else "☆"
        
        # Display Banner
        st.markdown(
            f'<div class="hero-container">'
            f'<div class="hero-city">{theme_dict["emoji"]} {c_name}, {c_country}</div>'
            f'<div style="font-size: 0.95rem; opacity: 0.7;">Local Time: {location.get("localtime")}</div>'
            f'<div class="hero-temp">{round(temp_val)}{st.session_state.temp_unit}</div>'
            f'<div class="hero-condition">'
            f'<img src="https:{cond_icon}" width="48" style="vertical-align: middle;">'
            f'<span>{cond_txt}  •  Feels like {round(feels_val)}{st.session_state.temp_unit}</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        
        # Quick interaction panel
        col_actions_1, col_actions_2, col_actions_3 = st.columns([1, 1, 1])
        with col_actions_1:
            if is_fav:
                if st.button("❤️ Remove from Favorites", use_container_width=True):
                    # Remove
                    val = c_name if c_name in st.session_state.favorites else f"{c_name}, {c_country}"
                    st.session_state.favorites.remove(val)
                    st.rerun()
            else:
                if st.button("⭐ Add to Favorites", use_container_width=True):
                    st.session_state.favorites.append(c_name)
                    st.rerun()
                    
        with col_actions_2:
            # Download PDF Report
            pdf_bytes = pdf_generator.generate_pdf_report(w_data, st.session_state.temp_unit)
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_bytes,
                file_name=f"SkyFlow_{c_name}_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        with col_actions_3:
            # Refresh button
            if st.button("🔄 Refresh Data", use_container_width=True):
                st.rerun()
                
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 3. Weather Metric Cards Grid
        st.markdown("<h3 style='font-weight:700; margin-bottom:15px; text-shadow: 0 2px 4px rgba(0,0,0,0.1);'>Key Weather Metrics</h3>", unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            humidity = current.get('humidity')
            st.markdown(ui_helpers.render_metric_card("Humidity", f"{humidity}%", "💧", "Atmospheric water vapor"), unsafe_allow_html=True)
            
            # Sunrise / Sunset
            astro = forecast_days[0].get('astro', {}) if forecast_days else {}
            sunrise = astro.get('sunrise')
            st.markdown(ui_helpers.render_metric_card("Sunrise", sunrise, "🌅", "Sun rises over horizon"), unsafe_allow_html=True)
            
        with col2:
            wind_speed = current.get('wind_mph' if st.session_state.temp_unit == '°F' else 'wind_kph')
            wind_speed_unit = "mph" if st.session_state.temp_unit == '°F' else "kph"
            wind_dir = current.get('wind_dir')
            st.markdown(ui_helpers.render_metric_card("Wind", f"{wind_speed} {wind_speed_unit}", "💨", f"Direction: {wind_dir}"), unsafe_allow_html=True)
            
            sunset = astro.get('sunset')
            st.markdown(ui_helpers.render_metric_card("Sunset", sunset, "🌇", "Sun sinks below horizon"), unsafe_allow_html=True)
            
        with col3:
            pressure = current.get('pressure_in' if st.session_state.temp_unit == '°F' else 'pressure_mb')
            pressure_unit = "in" if st.session_state.temp_unit == '°F' else "mb"
            st.markdown(ui_helpers.render_metric_card("Pressure", f"{pressure} {pressure_unit}", "⏲️", "Barometric pressure"), unsafe_allow_html=True)
            
            uv = current.get('uv')
            st.markdown(ui_helpers.render_metric_card("UV Index", uv, "☀️", f"Sun exposure risk"), unsafe_allow_html=True)
            
        with col4:
            vis = current.get('vis_miles' if st.session_state.temp_unit == '°F' else 'vis_km')
            vis_unit = "miles" if st.session_state.temp_unit == '°F' else "km"
            st.markdown(ui_helpers.render_metric_card("Visibility", f"{vis} {vis_unit}", "👁️", "Horizon visual range"), unsafe_allow_html=True)
            
            # AQI badge
            aqi = current.get('air_quality', {})
            epa_idx = aqi.get('us-epa-index', 1)
            aqi_badge = ui_helpers.render_aqi_badge(epa_idx)
            st.markdown(
                f'<div class="glass-card" style="display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 145px; padding: 15px;">'
                f'<div class="metric-title" style="margin-bottom: 2px;">Air Quality Index</div>'
                f'{aqi_badge}'
                f'</div>',
                unsafe_allow_html=True
            )
            
        # 4. Hourly Forecast Scroll & Charts
        st.markdown("<h3 style='font-weight:700; margin-top:20px; margin-bottom:15px;'>Hourly Forecast (Next 24h)</h3>", unsafe_allow_html=True)
        
        # Horizontal scroll container for hourly data
        hourly_list = get_next_24_hours(w_data)
        
        hourly_html_items = []
        for h_item in hourly_list:
            h_time = h_item.get('time', '')
            try:
                # Convert time string to hour representation
                parsed_time = datetime.datetime.strptime(h_time, "%Y-%m-%d %H:%M")
                h_display_time = parsed_time.strftime("%I %p")
            except Exception:
                h_display_time = h_time.split(" ")[-1]
                
            h_temp = h_item.get('temp_f' if st.session_state.temp_unit == '°F' else 'temp_c')
            h_icon = h_item.get('condition', {}).get('icon')
            h_hum = h_item.get('humidity')
            
            hourly_html_items.append(
                f'<div class="hourly-item">'
                f'<div class="hourly-time">{h_display_time}</div>'
                f'<img src="https:{h_icon}" width="36" style="margin:auto;">'
                f'<div class="hourly-temp">{round(h_temp)}°</div>'
                f'<div class="hourly-humidity">💧 {h_hum}%</div>'
                f'</div>'
            )
            
        st.markdown(
            f'<div class="hourly-container">'
            f'{"".join(hourly_html_items)}'
            f'</div>',
            unsafe_allow_html=True
        )
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Interactive Plotly Trend charts
        col_chart_left, col_chart_right = st.columns(2)
        
        # Prepare pandas dataframe for plotly
        times = []
        temps = []
        humidities = []
        winds = []
        
        for h_item in hourly_list:
            t_str = h_item.get('time')
            try:
                parsed_time = datetime.datetime.strptime(t_str, "%Y-%m-%d %H:%M")
                t_display = parsed_time.strftime("%I %p")
            except Exception:
                t_display = t_str
            times.append(t_display)
            temps.append(h_item.get('temp_f' if st.session_state.temp_unit == '°F' else 'temp_c'))
            humidities.append(h_item.get('humidity'))
            winds.append(h_item.get('wind_mph' if st.session_state.temp_unit == '°F' else 'wind_kph'))
            
        df_hourly = pd.DataFrame({
            "Time": times,
            "Temperature": temps,
            "Humidity": humidities,
            "Wind": winds
        })
        
        with col_chart_left:
            # Temperature Chart
            fig_temp = go.Figure()
            fig_temp.add_trace(go.Scatter(
                x=df_hourly["Time"],
                y=df_hourly["Temperature"],
                mode="lines+markers",
                line=dict(color="#00f2fe", width=3),
                marker=dict(size=6, color="#ffffff"),
                fill="tozeroy",
                fillcolor="rgba(0, 242, 254, 0.12)",
                hovertemplate="%{y:.1f}" + st.session_state.temp_unit + "<extra></extra>"
            ))
            fig_temp.update_layout(
                title=dict(text="Temperature Trend (24h)", font=dict(size=16, color='white', family='Outfit')),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color='white', family='Outfit'),
                margin=dict(l=10, r=10, t=50, b=10),
                height=300,
                xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)"),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)", ticksuffix=st.session_state.temp_unit),
                hovermode="x unified"
            )
            st.plotly_chart(fig_temp, use_container_width=True, config={"displayModeBar": False})
            
        with col_chart_right:
            # Combined Humidity & Wind Selector
            metric_option = st.segmented_control("Select Chart Trend", options=["Humidity Trend", "Wind Trend"], default="Humidity Trend")
            
            fig_trend = go.Figure()
            if metric_option == "Humidity Trend":
                fig_trend.add_trace(go.Scatter(
                    x=df_hourly["Time"],
                    y=df_hourly["Humidity"],
                    mode="lines+markers",
                    line=dict(color="#10b981", width=3),
                    marker=dict(size=6, color="#ffffff"),
                    fill="tozeroy",
                    fillcolor="rgba(16, 185, 129, 0.12)",
                    hovertemplate="%{y}%<extra></extra>"
                ))
                fig_trend.update_layout(
                    title=dict(text="Relative Humidity Trend (24h)", font=dict(size=16, color='white', family='Outfit')),
                    yaxis=dict(ticksuffix="%")
                )
            else:
                w_unit = "mph" if st.session_state.temp_unit == '°F' else "kph"
                fig_trend.add_trace(go.Scatter(
                    x=df_hourly["Time"],
                    y=df_hourly["Wind"],
                    mode="lines+markers",
                    line=dict(color="#f59e0b", width=3),
                    marker=dict(size=6, color="#ffffff"),
                    fill="tozeroy",
                    fillcolor="rgba(245, 158, 11, 0.12)",
                    hovertemplate="%{y:.1f} " + w_unit + "<extra></extra>"
                ))
                fig_trend.update_layout(
                    title=dict(text=f"Wind Speed Trend (24h)", font=dict(size=16, color='white', family='Outfit')),
                    yaxis=dict(ticksuffix=f" {w_unit}")
                )
                
            fig_trend.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color='white', family='Outfit'),
                margin=dict(l=10, r=10, t=50, b=10),
                height=300,
                xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)"),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)"),
                hovermode="x unified"
            )
            st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})
            
        # 5. 7-Day Forecast & Weather Maps Columns
        st.markdown("<br>", unsafe_allow_html=True)
        col_fc, col_map = st.columns([1, 1])
        
        with col_fc:
            st.markdown("<h3 style='font-weight:700; margin-bottom:15px;'>7-Day Weather Forecast</h3>", unsafe_allow_html=True)
            
            # Formulate Table data
            fc_list = []
            for f_day in forecast_days:
                date_str = f_day.get('date')
                try:
                    p_date = datetime.datetime.strptime(date_str, "%Y-%m-%d")
                    day_name = p_date.strftime("%A, %b %d")
                except Exception:
                    day_name = date_str
                    
                day_metrics = f_day.get('day', {})
                max_t = day_metrics.get('maxtemp_f' if st.session_state.temp_unit == '°F' else 'maxtemp_c')
                min_t = day_metrics.get('mintemp_f' if st.session_state.temp_unit == '°F' else 'mintemp_c')
                day_icon = day_metrics.get('condition', {}).get('icon')
                day_txt = day_metrics.get('condition', {}).get('text')
                rain_chance = day_metrics.get('daily_chance_of_rain', 0)
                
                fc_list.append({
                    "Day": day_name,
                    "Icon": f"https:{day_icon}",
                    "Condition": day_txt,
                    "High / Low": f"{round(max_t)}° / {round(min_t)}°{st.session_state.temp_unit.replace('°','')}",
                    "Rain %": f"💧 {rain_chance}%"
                })
                
            df_fc = pd.DataFrame(fc_list)
            
            # Display custom forecast rows using HTML inside card
            forecast_rows_html = []
            for idx, row in df_fc.iterrows():
                forecast_rows_html.append(
                    f'<div style="display: flex; align-items: center; justify-content: space-between; padding: 12px 10px; border-bottom: 1px solid rgba(255,255,255,0.06);">'
                    f'<div style="font-weight:600; width:140px; font-size:0.95rem;">{row["Day"]}</div>'
                    f'<div style="display:flex; align-items:center; width:150px; gap:8px;">'
                    f'<img src="{row["Icon"]}" width="30">'
                    f'<span style="font-size:0.85rem; opacity:0.8; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{row["Condition"]}</span>'
                    f'</div>'
                    f'<div style="font-weight:700; width:90px; text-align:right;">{row["High / Low"]}</div>'
                    f'<div style="width:70px; text-align:right; font-size:0.85rem; opacity:0.8; color:#60a5fa;">{row["Rain %"]}</div>'
                    f'</div>'
                )
                
            st.markdown(
                f'<div class="glass-card" style="padding: 15px 20px;">'
                f'{"".join(forecast_rows_html)}'
                f'</div>',
                unsafe_allow_html=True
            )
            
        with col_map:
            st.markdown("<h3 style='font-weight:700; margin-bottom:15px;'>Interactive Weather Map</h3>", unsafe_allow_html=True)
            
            # Embed Windy map at location coordinates
            lat = location.get('lat')
            lon = location.get('lon')
            if lat and lon:
                windy_iframe_url = f"https://embed.windy.com/embed2.html?lat={lat}&lon={lon}&zoom=5&level=surface&overlay=temp&menu=&message=true&marker=true&calendar=now&pressure=true&type=map&location=coordinates&detail=&detailLat={lat}&detailLon={lon}&metricWind=default&metricTemp=default&radarRange=-1"
                
                # Render using iframe in a card
                st.markdown(
                    f'<div class="glass-card" style="padding: 12px; height: 375px; overflow: hidden;">'
                    f'<iframe src="{windy_iframe_url}" width="100%" height="345px" frameborder="0" style="border-radius:12px;"></iframe>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                st.info("Weather Map coordinates not available.")
                
    except ValueError as val_err:
        err_msg = str(val_err)
        st.error(f"⚠️ Search Error: {err_msg}")
        if "API Error: Invalid or expired API Key" in err_msg or "Invalid or expired API Key" in err_msg or "401" in err_msg or "403" in err_msg:
            st.warning("The API key configured is invalid or expired. You can switch to Demo Mode to view realistic mock data instead.")
            if st.button("🔌 Switch to Demo Mode (Mock Data)", type="primary", use_container_width=True):
                st.session_state.force_demo = True
                st.rerun()
        else:
            st.info("Please verify the city name or check your API key in settings.")
    except ConnectionError as conn_err:
        st.error(f"📡 Connection Error: {str(conn_err)}")
        st.info("Could not reach weather service. Retrying or check network connection.")
    except Exception as e:
        st.error(f"💥 An unexpected error occurred: {str(e)}")


# VIEW 2: COMPARE CITIES
elif menu_selection == "Compare Cities":
    st.markdown("<h2 style='font-weight: 800; color: #ffffff;'>⚖️ City Weather Comparison</h2>", unsafe_allow_html=True)
    st.markdown("<p style='opacity:0.75;'>Compare live weather metrics, trends, and air quality indexes between two cities side-by-side.</p>", unsafe_allow_html=True)
    
    col_comp_1, col_comp_2 = st.columns(2)
    
    with col_comp_1:
        city_a = st.text_input("First City", value="London", key="compare_city_a")
    with col_comp_2:
        city_b = st.text_input("Second City", value="New York", key="compare_city_b")
        
    compare_btn = st.button("Compare Cities", type="primary", use_container_width=True)
    
    if (city_a and city_b) or compare_btn:
        try:
            with st.spinner("Fetching data for comparison..."):
                w_a = weather_api.fetch_weather_data(city_a, active_api_key)
                w_b = weather_api.fetch_weather_data(city_b, active_api_key)
                
            loc_a, cur_a = w_a.get('location', {}), w_a.get('current', {})
            loc_b, cur_b = w_b.get('location', {}), w_b.get('current', {})
            
            # Simple page background alignment (pick theme of City A)
            theme_dict = ui_helpers.get_weather_theme(cur_a.get('condition', {}).get('code', 1000), cur_a.get('is_day', 1))
            ui_helpers.apply_background_and_animation(theme_dict)
            
            is_f = (st.session_state.temp_unit == '°F')
            
            # Side by side layouts
            c1, c2 = st.columns(2)
            
            with c1:
                st.markdown(
                    f'<div class="glass-card" style="text-align: center; border-color: rgba(0, 242, 254, 0.4);">'
                    f'<h3 style="margin:0 0 5px 0; color:#00f2fe;">{loc_a.get("name")}, {loc_a.get("country")}</h3>'
                    f'<div style="font-size:2.8rem; font-weight:800; margin:15px 0;">{round(cur_a.get("temp_f" if is_f else "temp_c"))}{st.session_state.temp_unit}</div>'
                    f'<p style="margin:0; font-weight:500;">Feels like: {round(cur_a.get("feelslike_f" if is_f else "feelslike_c"))}°  |  {cur_a.get("condition", {}).get("text")}</p>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            with c2:
                st.markdown(
                    f'<div class="glass-card" style="text-align: center; border-color: rgba(168, 85, 247, 0.4);">'
                    f'<h3 style="margin:0 0 5px 0; color:#a855f7;">{loc_b.get("name")}, {loc_b.get("country")}</h3>'
                    f'<div style="font-size:2.8rem; font-weight:800; margin:15px 0;">{round(cur_b.get("temp_f" if is_f else "temp_c"))}{st.session_state.temp_unit}</div>'
                    f'<p style="margin:0; font-weight:500;">Feels like: {round(cur_b.get("feelslike_f" if is_f else "feelslike_c"))}°  |  {cur_b.get("condition", {}).get("text")}</p>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            # Metric comparisons table
            st.markdown("<h3 style='margin-top:20px; font-weight:700;'>Comparison Metrics</h3>", unsafe_allow_html=True)
            
            w_a_speed = cur_a.get('wind_mph' if is_f else 'wind_kph')
            w_b_speed = cur_b.get('wind_mph' if is_f else 'wind_kph')
            w_unit = "mph" if is_f else "kph"
            
            p_a = cur_a.get('pressure_in' if is_f else 'pressure_mb')
            p_b = cur_b.get('pressure_in' if is_f else 'pressure_mb')
            p_unit = "in" if is_f else "mb"
            
            aqi_a = cur_a.get('air_quality', {}).get('us-epa-index', 1)
            aqi_b = cur_b.get('air_quality', {}).get('us-epa-index', 1)
            
            comparison_rows = [
                ("Temperature", f"{cur_a.get('temp_f' if is_f else 'temp_c')}{st.session_state.temp_unit}", f"{cur_b.get('temp_f' if is_f else 'temp_c')}{st.session_state.temp_unit}"),
                ("Feels Like", f"{cur_a.get('feelslike_f' if is_f else 'feelslike_c')}{st.session_state.temp_unit}", f"{cur_b.get('feelslike_f' if is_f else 'feelslike_c')}{st.session_state.temp_unit}"),
                ("Humidity", f"{cur_a.get('humidity')}%", f"{cur_b.get('humidity')}%"),
                ("Wind Speed", f"{w_a_speed} {w_unit} ({cur_a.get('wind_dir')})", f"{w_b_speed} {w_unit} ({cur_b.get('wind_dir')})"),
                ("Pressure", f"{p_a} {p_unit}", f"{p_b} {p_unit}"),
                ("UV Index", str(cur_a.get('uv')), str(cur_b.get('uv'))),
                ("Visibility", f"{cur_a.get('vis_miles' if is_f else 'vis_km')} {w_unit.replace('ph','m')}", f"{cur_b.get('vis_miles' if is_f else 'vis_km')} {w_unit.replace('ph','m')}"),
                ("Air Quality Index (EPA)", f"Level {aqi_a}", f"Level {aqi_b}"),
                ("Sunrise Time", w_a.get('forecast', {}).get('forecastday', [{}])[0].get('astro', {}).get('sunrise', 'N/A'), w_b.get('forecast', {}).get('forecastday', [{}])[0].get('astro', {}).get('sunrise', 'N/A')),
                ("Sunset Time", w_a.get('forecast', {}).get('forecastday', [{}])[0].get('astro', {}).get('sunset', 'N/A'), w_b.get('forecast', {}).get('forecastday', [{}])[0].get('astro', {}).get('sunset', 'N/A'))
            ]
            
            comp_html_rows = []
            for metric_lbl, val_a, val_b in comparison_rows:
                comp_html_rows.append(
                    f'<div style="display: flex; align-items: center; justify-content: space-between; padding: 12px 15px; border-bottom: 1px solid rgba(255,255,255,0.06);">'
                    f'<div style="width: 250px; font-weight: 500; opacity: 0.85;">{metric_lbl}</div>'
                    f'<div style="width: 200px; text-align: left; color: #00f2fe; font-weight: 600;">{val_a}</div>'
                    f'<div style="width: 200px; text-align: left; color: #a855f7; font-weight: 600;">{val_b}</div>'
                    f'</div>'
                )
                
            st.markdown(
                f'<div class="glass-card" style="padding: 15px 25px;">'
                f'<div style="display: flex; align-items: center; justify-content: space-between; padding: 0 15px 12px 15px; border-bottom: 2px solid rgba(255,255,255,0.1); font-weight: 700; font-size: 1.05rem;">'
                f'<div style="width: 250px;">Metric</div>'
                f'<div style="width: 200px; color: #00f2fe; text-align: left;">{loc_a.get("name")}</div>'
                f'<div style="width: 200px; color: #a855f7; text-align: left;">{loc_b.get("name")}</div>'
                f'</div>'
                f'{"".join(comp_html_rows)}'
                f'</div>',
                unsafe_allow_html=True
            )
            
            # Interactive Plotly Trend charts comparison (next 24h temperature)
            st.markdown("<br><h3 style='font-weight: 700;'>Temperature Trend Comparison (24h)</h3>", unsafe_allow_html=True)
            
            hourly_a = get_next_24_hours(w_a)
            hourly_b = get_next_24_hours(w_b)
            
            times_comp = []
            temps_a = []
            temps_b = []
            
            for h_a, h_b in zip(hourly_a, hourly_b):
                t_str = h_a.get('time')
                try:
                    parsed_time = datetime.datetime.strptime(t_str, "%Y-%m-%d %H:%M")
                    t_display = parsed_time.strftime("%I %p")
                except Exception:
                    t_display = t_str
                times_comp.append(t_display)
                temps_a.append(h_a.get('temp_f' if is_f else 'temp_c'))
                temps_b.append(h_b.get('temp_f' if is_f else 'temp_c'))
                
            fig_compare = go.Figure()
            fig_compare.add_trace(go.Scatter(
                x=times_comp,
                y=temps_a,
                mode="lines+markers",
                name=loc_a.get("name"),
                line=dict(color="#00f2fe", width=3),
                hovertemplate="%{y:.1f}" + st.session_state.temp_unit
            ))
            fig_compare.add_trace(go.Scatter(
                x=times_comp,
                y=temps_b,
                mode="lines+markers",
                name=loc_b.get("name"),
                line=dict(color="#a855f7", width=3),
                hovertemplate="%{y:.1f}" + st.session_state.temp_unit
            ))
            
            fig_compare.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color='white', family='Outfit'),
                margin=dict(l=10, r=10, t=30, b=10),
                height=350,
                xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)"),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)", ticksuffix=st.session_state.temp_unit),
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig_compare, use_container_width=True, config={"displayModeBar": False})
            
        except Exception as e:
            err_msg = str(e)
            st.error(f"Comparison failed: {err_msg}")
            if "API Error: Invalid or expired API Key" in err_msg or "Invalid or expired API Key" in err_msg or "401" in err_msg or "403" in err_msg:
                st.warning("The API key configured is invalid or expired. You can switch to Demo Mode to view realistic mock data instead.")
                if st.button("🔌 Switch to Demo Mode (Mock Data)", type="primary", use_container_width=True, key="compare_switch_demo"):
                    st.session_state.force_demo = True
                    st.rerun()
            else:
                st.info("Check city names and API key status.")


# VIEW 3: MY FAVORITES & HISTORY
elif menu_selection == "My Favorites & History":
    st.markdown("<h2 style='font-weight: 800; color: #ffffff;'>⭐ My Saved Places & History</h2>", unsafe_allow_html=True)
    st.markdown("<p style='opacity:0.75;'>Quickly navigate to your bookmarked locations and manage your recent search history.</p>", unsafe_allow_html=True)
    
    # Render favorite locations with current condition summary
    st.markdown("### Favorite Locations")
    if not st.session_state.favorites:
        st.info("You don't have any bookmarked locations yet. Search for a city and click 'Add to Favorites' to display them here.")
    else:
        # Create columns for favorite cards
        col_favs = st.columns(min(len(st.session_state.favorites), 4))
        for idx, fav_city in enumerate(st.session_state.favorites):
            col_idx = idx % len(col_favs)
            with col_favs[col_idx]:
                try:
                    # Fetch minimal quick weather metrics
                    fav_w = weather_api.fetch_weather_data(fav_city, active_api_key)
                    loc_info = fav_w.get('location', {})
                    cur_info = fav_w.get('current', {})
                    
                    is_f = (st.session_state.temp_unit == '°F')
                    temp_val = cur_info.get('temp_f' if is_f else 'temp_c')
                    cond_txt = cur_info.get('condition', {}).get('text')
                    icon_url = cur_info.get('condition', {}).get('icon')
                    
                    # Display card
                    st.markdown(
                        f'<div class="glass-card" style="text-align: center; padding: 20px 10px; margin-bottom:10px;">'
                        f'<div style="font-weight: 700; font-size: 1.15rem; color:#00f2fe;">{loc_info.get("name")}</div>'
                        f'<div style="font-size:0.75rem; opacity:0.6;">{loc_info.get("country")}</div>'
                        f'<div style="margin:10px 0;"><img src="https:{icon_url}" width="38"></div>'
                        f'<div style="font-size: 2rem; font-weight: 800;">{round(temp_val)}°</div>'
                        f'<div style="font-size:0.8rem; opacity:0.85;">{cond_txt}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                    
                    btn_col_1, btn_col_2 = st.columns(2)
                    with btn_col_1:
                        if st.button("Load Weather", key=f"load_fav_{idx}", use_container_width=True):
                            st.session_state.city = fav_city
                            st.rerun()
                    with btn_col_2:
                        if st.button("Remove", key=f"rem_fav_{idx}", use_container_width=True):
                            st.session_state.favorites.remove(fav_city)
                            st.rerun()
                except Exception:
                    # Fallback card if fetch fails
                    st.markdown(
                        f'<div class="glass-card" style="text-align: center; padding: 20px 10px; margin-bottom:10px;">'
                        f'<div style="font-weight: 700; font-size: 1.15rem; color:#f8fafc;">{fav_city}</div>'
                        f'<div style="font-size: 0.8rem; margin:15px 0; color:#ef4444;">Offline / Error</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                    if st.button("Remove Bookmarked City", key=f"rem_fav_err_{idx}", use_container_width=True):
                        st.session_state.favorites.remove(fav_city)
                        st.rerun()
                        
    st.markdown("<br>### Search History", unsafe_allow_html=True)
    if not st.session_state.search_history:
        st.info("Your search history is currently empty.")
    else:
        st.write("Click any city below to quickly load its dashboard:")
        
        # Display history as list of clickable pills
        col_hist = st.columns(4)
        for idx, hist_city in enumerate(st.session_state.search_history):
            col_idx = idx % 4
            with col_hist[col_idx]:
                if st.button(f"🔍 {hist_city}", key=f"hist_pills_{idx}", use_container_width=True):
                    st.session_state.city = hist_city
                    st.rerun()
                    
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️ Clear Search History", use_container_width=True):
            st.session_state.search_history = []
            st.rerun()


# VIEW 4: SETTINGS & HELP
elif menu_selection == "Settings & Help":
    st.markdown("<h2 style='font-weight: 800; color: #ffffff;'>⚙️ App Settings & API Info</h2>", unsafe_allow_html=True)
    st.markdown("<p style='opacity:0.75;'>Configure API tokens, reset preferences, and read instructions on utilizing SkyFlow Weather.</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("### 🔑 API Key Configuration")
    st.markdown(
        "By default, SkyFlow runs in **Demo Mode** using simulated high-fidelity weather conditions. "
        "To fetch live, real-world data, you need to sign up for a free developer token from [WeatherAPI.com](https://www.weatherapi.com) and paste it below."
    )
    
    user_key_input = st.text_input(
        "Enter WeatherAPI.com API Key",
        value=st.session_state.custom_api_key,
        type="password",
        placeholder="Paste API token here..."
    )
    
    col_save, col_clear = st.columns(2)
    with col_save:
        if st.button("Save API Key", use_container_width=True, type="primary"):
            st.session_state.custom_api_key = user_key_input
            st.session_state.force_demo = False  # Reset force demo flag
            st.toast("API Key updated!", icon="🔑")
            st.rerun()
    with col_clear:
        if st.button("Reset to Default (Demo)", use_container_width=True):
            st.session_state.custom_api_key = ""
            st.session_state.force_demo = False  # Reset force demo flag
            st.toast("Reverted to Demo Mode", icon="🔄")
            st.rerun()
            
    st.markdown("---")
    
    st.markdown("### 📋 Quick Help & Setup Instructions")
    st.markdown(
        """
        1. **Live Weather Setup**:
           - Create an account on [WeatherAPI.com](https://www.weatherapi.com).
           - Retrieve your API key from the developer console.
           - Paste it into the **API Key Configuration** field above and click **Save API Key**.
           - Alternatively, store it in `.streamlit/secrets.toml` as `WEATHER_API_KEY = "your_key"`.
           
        2. **Dashboard Features**:
           - **PDF Download**: Instantly download a clean, structured weather digest.
           - **Interactive Map**: Navigate wind speeds, rainfall, and temperatures globally with the Windy.com iframe.
           - **Unit Toggling**: Switch dynamically between metric (°C/kph/mb) and imperial (°F/mph/in) across all views.
           - **Auto-Location Detection**: Fallback geolocator automatically detects your city on startup.
        
        3. **Technical Details**:
           - Built entirely with **Streamlit** and **Python**.
           - Styled using custom CSS with **glassmorphism** styling, responsive cards, and dynamic keyframe animations.
           - Interactive metrics graphs built using **Plotly**.
           - PDF summaries compiled using **ReportLab**.
        """
    )
