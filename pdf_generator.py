import io
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf_report(weather_data, unit='°C'):
    """
    Generates a professional PDF weather report in memory using ReportLab.
    Returns:
        bytes: PDF data buffer.
    """
    buffer = io.BytesIO()
    
    # Page setup
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    story = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Custom Styles to match dashboard palette
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#0284c7'), # Sky blue theme
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=15
    )
    
    section_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=15,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155')
    )
    
    bold_body_style = ParagraphStyle(
        'BodyTextDarkBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.white
    )
    
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#334155')
    )
    
    # Header Banner Info
    location = weather_data.get('location', {})
    city_name = location.get('name', 'Unknown City')
    region = location.get('region', '')
    country = location.get('country', '')
    local_time = location.get('localtime', '')
    
    loc_str = f"{city_name}"
    if region:
        loc_str += f", {region}"
    if country:
        loc_str += f", {country}"
        
    story.append(Paragraph(f"Weather Report: {city_name}", title_style))
    story.append(Paragraph(f"Location: {loc_str}  |  Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %I:%M %p')} (Local Time: {local_time})", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e1'), spaceBefore=0, spaceAfter=15))
    
    # SECTION 1: CURRENT CONDITIONS
    story.append(Paragraph("Current Weather Details", section_style))
    
    current = weather_data.get('current', {})
    is_f = (unit == '°F')
    
    temp = current.get('temp_f' if is_f else 'temp_c', 0)
    feels_like = current.get('feelslike_f' if is_f else 'feelslike_c', 0)
    condition_text = current.get('condition', {}).get('text', 'N/A')
    
    wind_speed = f"{current.get('wind_mph', 0)} mph" if is_f else f"{current.get('wind_kph', 0)} kph"
    wind_dir = current.get('wind_dir', 'N/A')
    humidity = f"{current.get('humidity', 0)}%"
    pressure = f"{current.get('pressure_in', 0)} in" if is_f else f"{current.get('pressure_mb', 0)} mb"
    visibility = f"{current.get('vis_miles', 0)} miles" if is_f else f"{current.get('vis_km', 0)} km"
    uv_index = str(current.get('uv', 0))
    
    # Get Astronomy info from forecast day 0 (today)
    astro = {}
    forecast_days = weather_data.get('forecast', {}).get('forecastday', [])
    if forecast_days:
        astro = forecast_days[0].get('astro', {})
        
    sunrise = astro.get('sunrise', 'N/A')
    sunset = astro.get('sunset', 'N/A')
    
    # Setup Metrics Table layout (4x4 table grid)
    metrics_data = [
        [
            Paragraph("Temperature:", bold_body_style), Paragraph(f"{temp}{unit}", body_style),
            Paragraph("Feels Like:", bold_body_style), Paragraph(f"{feels_like}{unit}", body_style)
        ],
        [
            Paragraph("Condition:", bold_body_style), Paragraph(condition_text, body_style),
            Paragraph("Wind Speed:", bold_body_style), Paragraph(f"{wind_speed} ({wind_dir})", body_style)
        ],
        [
            Paragraph("Humidity:", bold_body_style), Paragraph(humidity, body_style),
            Paragraph("Pressure:", bold_body_style), Paragraph(pressure, body_style)
        ],
        [
            Paragraph("Visibility:", bold_body_style), Paragraph(visibility, body_style),
            Paragraph("UV Index:", bold_body_style), Paragraph(uv_index, body_style)
        ],
        [
            Paragraph("Sunrise:", bold_body_style), Paragraph(sunrise, body_style),
            Paragraph("Sunset:", bold_body_style), Paragraph(sunset, body_style)
        ]
    ]
    
    t_metrics = Table(metrics_data, colWidths=[100, 160, 100, 160])
    t_metrics.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor('#f1f5f9')),
    ]))
    story.append(t_metrics)
    story.append(Spacer(1, 15))
    
    # SECTION 2: AIR QUALITY INDEX (AQI)
    aqi = current.get('air_quality', {})
    if aqi:
        story.append(Paragraph("Air Quality Index (AQI)", section_style))
        epa_index = aqi.get('us-epa-index', 1)
        
        aqi_labels = {
            1: "Good (Level 1)",
            2: "Moderate (Level 2)",
            3: "Unhealthy for Sensitive Groups (Level 3)",
            4: "Unhealthy (Level 4)",
            5: "Very Unhealthy (Level 5)",
            6: "Hazardous (Level 6)"
        }
        aqi_status = aqi_labels.get(epa_index, "Unknown")
        
        aqi_data = [
            [
                Paragraph("US-EPA Category:", bold_body_style), Paragraph(aqi_status, body_style),
                Paragraph("CO:", bold_body_style), Paragraph(f"{aqi.get('co', 0):.1f} µg/m³", body_style)
            ],
            [
                Paragraph("PM2.5:", bold_body_style), Paragraph(f"{aqi.get('pm2_5', 0):.1f} µg/m³", body_style),
                Paragraph("NO2:", bold_body_style), Paragraph(f"{aqi.get('no2', 0):.1f} µg/m³", body_style)
            ],
            [
                Paragraph("PM10:", bold_body_style), Paragraph(f"{aqi.get('pm10', 0):.1f} µg/m³", body_style),
                Paragraph("O3:", bold_body_style), Paragraph(f"{aqi.get('o3', 0):.1f} µg/m³", body_style)
            ]
        ]
        t_aqi = Table(aqi_data, colWidths=[110, 150, 100, 160])
        t_aqi.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor('#f1f5f9')),
        ]))
        story.append(t_aqi)
        story.append(Spacer(1, 15))
        
    # SECTION 3: 7-DAY FORECAST
    if forecast_days:
        story.append(Paragraph("7-Day Weather Forecast", section_style))
        
        # Forecast table header
        forecast_table_data = [
            [
                Paragraph("Date", table_header_style),
                Paragraph("Condition", table_header_style),
                Paragraph("Max Temp", table_header_style),
                Paragraph("Min Temp", table_header_style),
                Paragraph("Humidity", table_header_style),
                Paragraph("Rain %", table_header_style)
            ]
        ]
        
        for f_day in forecast_days:
            # Parse date string
            date_str = f_day.get('date', '')
            try:
                date_parsed = datetime.datetime.strptime(date_str, "%Y-%m-%d")
                date_formatted = date_parsed.strftime("%a, %b %d")
            except Exception:
                date_formatted = date_str
                
            day_metrics = f_day.get('day', {})
            max_t = day_metrics.get('maxtemp_f' if is_f else 'maxtemp_c', 0)
            min_t = day_metrics.get('mintemp_f' if is_f else 'mintemp_c', 0)
            cond_txt = day_metrics.get('condition', {}).get('text', 'N/A')
            avg_hum = f"{day_metrics.get('avghumidity', 0)}%"
            rain_chance = f"{day_metrics.get('daily_chance_of_rain', 0)}%"
            
            forecast_table_data.append([
                Paragraph(date_formatted, table_cell_style),
                Paragraph(cond_txt, table_cell_style),
                Paragraph(f"{max_t}{unit}", table_cell_style),
                Paragraph(f"{min_t}{unit}", table_cell_style),
                Paragraph(avg_hum, table_cell_style),
                Paragraph(rain_chance, table_cell_style)
            ])
            
        t_forecast = Table(forecast_table_data, colWidths=[90, 160, 70, 70, 70, 60])
        t_forecast.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0284c7')),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')])
        ]))
        story.append(t_forecast)
        
    # Build Document
    doc.build(story)
    
    buffer.seek(0)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
