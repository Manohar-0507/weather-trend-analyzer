import json

# Weather Analysis Of PAST 14 TO 7 DAYS
# INPUT PLACE NAME , RETURNS MAX TEMp, MEAN TEMP AND MEAN TEMP 
# WITH AI ANALYZER FOR TRAVEL ADVICE
import os
from datetime import datetime, timedelta

import matplotlib.pyplot as plot
import pandas as pd
import requests
from dotenv import load_dotenv
from google import genai

load_dotenv()


def build_weather_summary(df: pd.DataFrame, city_name: str) -> str:
    """Create a concise text summary from the weather DataFrame."""
    start_date = df["date"].min()
    end_date = df["date"].max()
    avg_mean = round(df["mean_temp"].mean(), 1)
    min_temp = round(df["min_temp"].min(), 1) if "min_temp" in df.columns else None
    max_temp = round(df["max_temp"].max(), 1) if "max_temp" in df.columns else None

    lines = [
        f"City: {city_name}",
        f"Period: {start_date} to {end_date}",
        f"Average mean temperature: {avg_mean} C",
    ]
    if min_temp is not None:
        lines.append(f"Lowest temperature: {min_temp} C")
    if max_temp is not None:
        lines.append(f"Highest temperature: {max_temp} C")

    return "\n".join(lines)


def get_ai_weather_advice(df: pd.DataFrame, city_name: str) -> str:
    """Generate a weather summary plus clothing and travel advice via Gemini."""
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        return "AI advice skipped: set the GEMINI_API_KEY environment variable to enable it."

    summary_text = build_weather_summary(df, city_name)
    prompt = (
        "Based on the weather data below, write a short, practical response with three sections:\n"
        "1. Weather Summary (2-3 sentences)\n"
        "2. Clothing Recommendations (bullet points)\n"
        "3. Travel & Outdoor Tips (bullet points)\n\n"
        f"{summary_text}"
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
        )
        return response.text.strip() if response.text else "No AI advice text returned."
    except Exception as exc:
        return f"AI advice unavailable due to an API error: {exc}"


def get_lat_long(place):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": place.strip(), "count": 1, "language": "en", "format": "json"}

    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as e:
        print(f"Network Error: {e}")
        return None, None

    if response.status_code == 200:
        data = response.json()
        if data.get("results"):
            return data["results"][0]["latitude"], data["results"][0]["longitude"]
        else:
            print("Place not Found")
            return None, None
    else:
        print(f"Error: {response.status_code}")
        return None, None


def get_analysis(latitude, longitude, city_name):
    # Extracts weather of last 14 to 7 days
    today = datetime.now()  # Todays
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
                "date": daily_data["time"],
                "max_temp": daily_data["temperature_2m_max"],
                "min_temp": daily_data["temperature_2m_min"],
                "mean_temp": daily_data["temperature_2m_mean"],
            }
        )

        # Convert date string into date time
        df["date"] = pd.to_datetime(df["date"])
        print(df)

        # Plot
        plot.figure(figsize=[10, 6])
        plot.plot(df["date"], df["max_temp"], marker="X", label="Max Temp")
        plot.plot(
            df["date"], df["mean_temp"], marker="o", linestyle="--", label="Mean Temp"
        )
        plot.plot(df["date"], df["min_temp"], marker="X", label="Min Temp")

        # Label them
        plot.xlabel("Date")
        plot.ylabel("Temperature (* C)")
        plot.title(f" Weather of {city_name} - Past( 14 to 7) days")
        plot.legend()

        # For Better Readability, Rotate x axis dates
        plot.xticks(rotation=45)
        plot.tight_layout()

        plot.savefig("Weather.png")
        plot.show()

    else:
        print(f" Weather API Error: {response.status_code}")

    print("\n--- AI Weather & Travel Advisor ---")
    advice = get_ai_weather_advice(df, city_name)
    print(advice)


city_name = input("Enter city name: ")

latitude, longitude = get_lat_long(city_name)

if latitude is None or longitude is None:
    print("Cannot generate analysis")
else:
    get_analysis(latitude, longitude, city_name)
