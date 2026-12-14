"""Free weather lookup via the Open-Meteo API (no API key required).

Location is optional and privacy-preserving by design:
- Coordinates are only ever taken from the device's own geolocation,
  filled in by the browser after the farmer taps "Use my location"
  (which triggers the browser permission prompt). Nothing is requested
  automatically on page load, and there is intentionally no way to type
  coordinates or a place name into this app.
- If the farmer declines or the device has no location, we fall back to
  Lilongwe, Malawi as a clearly labelled default.
"""
import json
import urllib.error
import urllib.parse
import urllib.request
from django.utils.translation import gettext as _

OPEN_METEO_URL = 'https://api.open-meteo.com/v1/forecast'
DEFAULT_LATITUDE = -13.9626   # Lilongwe, Malawi
DEFAULT_LONGITUDE = 33.7742
DEFAULT_LOCATION_NAME = 'Lilongwe'


class WeatherUnavailable(Exception):
    pass


# WMO weather codes returned by Open-Meteo -> (label, Bootstrap icon)
WMO_CODES = {
    0: ('Clear sky', 'bi-sun'),
    1: ('Mainly clear', 'bi-sun'),
    2: ('Partly cloudy', 'bi-cloud-sun'),
    3: ('Overcast', 'bi-cloud'),
    45: ('Fog', 'bi-cloud-fog'),
    48: ('Icy fog', 'bi-cloud-fog'),
    51: ('Light drizzle', 'bi-cloud-drizzle'),
    53: ('Moderate drizzle', 'bi-cloud-drizzle'),
    55: ('Dense drizzle', 'bi-cloud-drizzle'),
    61: ('Slight rain', 'bi-cloud-rain'),
    63: ('Moderate rain', 'bi-cloud-rain'),
    65: ('Heavy rain', 'bi-cloud-rain-heavy'),
    66: ('Freezing rain', 'bi-cloud-rain'),
    67: ('Freezing rain', 'bi-cloud-rain'),
    71: ('Slight snow', 'bi-snowflake'),
    73: ('Moderate snow', 'bi-snowflake'),
    75: ('Heavy snow', 'bi-snowflake'),
    77: ('Snow grains', 'bi-snowflake'),
    80: ('Light rain showers', 'bi-cloud-rain'),
    81: ('Moderate rain showers', 'bi-cloud-rain'),
    82: ('Violent rain showers', 'bi-cloud-rain-heavy'),
    85: ('Snow showers', 'bi-snowflake'),
    86: ('Snow showers', 'bi-snowflake'),
    95: ('Thunderstorm', 'bi-cloud-lightning-rain'),
    96: ('Thunderstorm with hail', 'bi-cloud-lightning-rain'),
    99: ('Thunderstorm with hail', 'bi-cloud-lightning-rain'),
}


def describe_weather(code):
    label, icon = WMO_CODES.get(code, ('Unknown conditions', 'bi-cloud'))
    return {'code': code, 'label': label, 'icon': icon}


def parse_coordinates(params):
    """Return (latitude, longitude, source) where source is 'device',
    'invalid' or 'default'. Only coordinates supplied by the device
    geolocation flow are honoured; anything unparsable falls back."""
    lat_raw = params.get('lat')
    lon_raw = params.get('lon')
    if lat_raw is None and lon_raw is None:
        return DEFAULT_LATITUDE, DEFAULT_LONGITUDE, 'default'
    try:
        lat = float(lat_raw)
        lon = float(lon_raw)
    except (TypeError, ValueError):
        return DEFAULT_LATITUDE, DEFAULT_LONGITUDE, 'invalid'
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return DEFAULT_LATITUDE, DEFAULT_LONGITUDE, 'invalid'
    return lat, lon, 'device'


def fetch_weather(latitude, longitude, timeout=8):
    """Fetch current conditions and a 7-day forecast from Open-Meteo."""
    query = urllib.parse.urlencode({
        'latitude': latitude,
        'longitude': longitude,
        'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,wind_direction_10m',
        'daily': 'weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max',
        'timezone': 'auto',
        'forecast_days': 7,
    })
    request = urllib.request.Request(
        f'{OPEN_METEO_URL}?{query}',
        headers={'User-Agent': 'MlimiHub/1.0 (weather page)'},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode('utf-8'))
    except (urllib.error.URLError, OSError, TimeoutError, ValueError, UnicodeDecodeError) as exc:
        raise WeatherUnavailable(str(exc)) from exc

    try:
        current = payload['current']
        daily = payload['daily']
        result_current = {
            'temperature': current.get('temperature_2m'),
            'feels_like': current.get('apparent_temperature'),
            'humidity': current.get('relative_humidity_2m'),
            'wind_speed': current.get('wind_speed_10m'),
            'wind_direction': current.get('wind_direction_10m'),
            'time': current.get('time'),
            **describe_weather(current.get('weather_code')),
        }
        result_daily = []
        for index, date in enumerate(daily['time']):
            result_daily.append({
                'date': date,
                'temperature_max': daily['temperature_2m_max'][index],
                'temperature_min': daily['temperature_2m_min'][index],
                'precipitation_probability': daily['precipitation_probability_max'][index],
                'precipitation_sum': daily['precipitation_sum'][index],
                'wind_speed_max': daily['wind_speed_10m_max'][index],
                **describe_weather(daily['weather_code'][index]),
            })
    except (KeyError, TypeError, IndexError) as exc:
        raise WeatherUnavailable(str(exc)) from exc
    return {'current': result_current, 'daily': result_daily, 'timezone_name': payload.get('timezone', '')}


def farming_tips(weather):
    """Simple, dosage-free planning hints derived from the forecast."""
    tips = []
    try:
        today = weather['daily'][0]
        current = weather['current']
        precip = today.get('precipitation_probability') or 0
        expected_rain = today.get('precipitation_sum') or 0
        wind = current.get('wind_speed') or 0
        humidity = current.get('humidity') or 0
        if precip >= 60 or expected_rain >= 5:
            tips.append(_('Rain is likely today. Consider delaying spraying and harvesting until conditions are dry and safe.'))
        elif precip >= 40:
            tips.append(_('Some rain is possible today. Plan watering and spraying around the expected change in weather.'))
        else:
            tips.append(_('Dry conditions are expected today. A good day for field work such as weeding, inspecting crops and preparing land.'))
        if wind >= 30:
            tips.append(_('Strong wind is expected. Secure light farm structures and avoid spraying in windy conditions.'))
        if humidity >= 85:
            tips.append(_('Humidity is high, which favours fungal disease. Inspect leaves closely and improve airflow around plants where you can.'))
        if 'thunder' in str(today.get('label', '')).lower():
            tips.append(_('Thunderstorms are expected. Avoid open-field work during lightning and keep livestock under safe shelter.'))
    except (KeyError, IndexError, TypeError):
        return []
    return tips
