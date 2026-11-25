from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import pandas as pd
import requests


def get_lat_long(place):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": place.strip(), "count": 1, "language": "en", "format": "json"}

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as e:
        print(f"Network Error: {e}")
        return None, None

    if(response.status_code == 200):
        data = response.json()
        if data.get('results'):
            return data["results"][0]["latitude"],data["results"][0]["longitude"]
        else:
            print("Place not Found")
            return None,None
    else:
         print(f"Error: {response.status_code}")
         return None,None


def get_analysis(latitude,longitude,place):
# Extracts weather of last 14 to 7 days
    today = datetime.now()  #Todays
    last_week = today - timedelta(days=7)
    last_last_week = last_week - timedelta(days=7)

    # We need to format date , as API expect YYYY-MM-DD
    start_date = last_last_week.strftime("%Y-%m-%d")
    end_date = last_week.strftime("%Y-%m-%d")

    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min",
        "timezone": "auto",
        "models": "era5",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as e:
        print(f"Network Error: {e}")
        return

if __name__ == "__main__":
    place = input("Enter Place: ").strip()
    latitude, longitude = get_lat_long(place)

    if latitude is None or longitude is None:
        print("Cannot generate analysis.")
    else:
        get_analysis(latitude, longitude, place)