from datetime import datetime, timedelta
import requests
import json
import pandas as pd
import matplotlib.pyplot as plot

# Weather Analysis Of PAST 14 TO 7 DAYS
# INPUT PLACE NAME , RETURNS MAX TEMOP AND MEAN TEMP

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

    if response.status_code == 200:
        data = response.json()
        if not data.get("daily") or not data["daily"].get("time"):
            print("No daily weather data returned for this range.")
            return

        print(json.dumps(data, indent=4))
        print(f" Daily mean temperature :  {data['daily']['temperature_2m_mean']}")

        daily_data = data["daily"]
        df = pd.DataFrame(
        {
        'date': daily_data["time"],
        'max_temp': daily_data["temperature_2m_max"],
        'min_temp': daily_data["temperature_2m_min"],
        'mean_temp': daily_data["temperature_2m_mean"]
        }
        )

        #Convert date string into date time
        df['date']=pd.to_datetime(df['date'])
        print(df)


        # Plot 
        plot.figure(figsize=[10,6])
        plot.plot(df["date"],df["max_temp"],marker='X',label="Max Temp")
        plot.plot(df["date"],df["mean_temp"],marker='o',linestyle="--",label="Mean Temp")
        plot.plot(df["date"],df["min_temp"],marker='X',label="Min Temp")

        # Label them
        plot.xlabel("Date")
        plot.ylabel("Temperature (* C)")
        plot.title(f" Weather of {place} - Past( 14 to 7) days")
        plot.legend()

        # For Better Readability, Rotate x axis dates
        plot.xticks(rotation=45)
        plot.tight_layout()

        plot.savefig("Weather.png")
        plot.show()

    else:
        print(f" Weather API Error: {response.status_code}")


place=input("Enter Place: ")

latitude,longitude = get_lat_long(place)

if latitude is None or longitude is None:
    print("Cannot generate analysis")
else:
    get_analysis(latitude,longitude,place)