# 🌤️ SkyFlow: Premium Weather Dashboard

SkyFlow is a modern, professional, and fully responsive Weather Dashboard built using Streamlit and Python. It offers a premium SaaS-like user experience featuring dynamic weather gradients, micro-animations, interactive Plotly visualizations, live comparisons, custom-designed metrics cards, and a built-in PDF report download option.

---

## ✨ Features

- **Premium UI/UX Design**: Uses a custom CSS-infused glassmorphism theme, rounded card containers, modern typography (Google Fonts Outfit), and subtle micro-animations (e.g. falling rain, floating clouds, falling snow, and twinkling stars) that adapt dynamically based on the current weather condition.
- **Detailed Live Metrics**: Displays city details, large temperature indicators, "Feels Like" temperature, weather descriptions, wind velocity & direction, humidity levels, barometric pressure, horizontal visibility, UV index, and sunrise/sunset times.
- **Scrollable Hourly Forecast**: Displays a 24-hour horizontal scrolling forecast of temperatures and weather conditions.
- **7-Day Weather Forecast**: Renders a weekly outlook detailing high/low limits, weather condition summaries, and rain probabilities.
- **Air Quality Index (AQI)**: Features US-EPA AQI category indicators along with individual pollutant concentration values ($PM2.5$, $PM10$, $CO$, $NO_2$, $O_3$, $SO_2$).
- **Interactive Weather Maps**: Embeds a live Windy.com interactive map centered on the searched city's exact coordinates.
- **City Weather Comparison**: Compare two cities side-by-side on all weather metrics, AQI scales, and a 24h temperature trend comparison chart.
- **Favorites & History Management**: Save your bookmarked locations, quick-load dashboard views, and check recent search history.
- **Unit Toggling**: Switch dynamically between metric ($\text{°C}$, $\text{kph}$, $\text{mb}$) and imperial ($\text{°F}$, $\text{mph}$, $\text{in}$) units.
- **PDF Report Exporter**: In-memory compilation and download of structured PDF summaries using `ReportLab`.
- **IP-Based Geolocation**: Auto-detects the user's location on startup based on their public IP.

---

## 🛠️ Tech Stack

- **Framework**: Streamlit (latest)
- **Visuals**: Vanilla CSS (glassmorphism rules), HTML injections, Windy Map iframe
- **Charts**: Plotly Express & Graph Objects
- **Data Manipulation**: Pandas
- **PDF Generation**: ReportLab
- **API**: WeatherAPI.com (supports AQI, Astronomy, and Forecasts in a single query)

---

## 🚀 Quick Start Guide

### 1. Clone or Copy the Files
Ensure you have the following structure in your workspace:
```text
wetherapp/
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml
├── app.py
├── weather_api.py
├── ui_helpers.py
├── pdf_generator.py
├── requirements.txt
└── README.md
```

### 2. Install Dependencies
Make sure you have Python 3.9+ installed. Run:
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
SkyFlow is configured to run in **Demo Mode (Mock Data)** by default so it works immediately. To fetch real-world data, you need an API key from [WeatherAPI.com](https://www.weatherapi.com) (free tier covers all endpoints used).

You have two ways to configure the API key:

#### Option A: Streamlit Secrets (Recommended)
Open `.streamlit/secrets.toml` and replace the placeholder key:
```toml
WEATHER_API_KEY = "your_actual_weatherapi_key_here"
```

#### Option B: In-App Settings
1. Start the app.
2. Go to the **Settings & Help** tab in the sidebar navigation.
3. Paste your API key into the input field and click **Save API Key**.

### 4. Run the Application
Start the Streamlit application using the CLI:
```bash
streamlit run app.py
```
The app should automatically launch in your browser at `http://localhost:8501`.

---

## 🔒 Security Best Practices
- Never commit your `.streamlit/secrets.toml` with actual API keys to a public GitHub repository. Add `.streamlit/secrets.toml` to your `.gitignore` file.
- If you deploy to Streamlit Community Cloud, enter your API key under **Secrets** in the App Settings.

---

## 💡 Troubleshooting
- **City Not Found**: Check spelling. WeatherAPI is highly resilient, but ensures the city names are comma-separated with country codes if they are ambiguous (e.g. `Springfield, US`).
- **Connection Error**: Ensure your network has access to `http://api.weatherapi.com` and `http://ip-api.com` for IP detection.
