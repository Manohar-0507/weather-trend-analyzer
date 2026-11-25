# Weather Trend Analyzer

A beginner-friendly Python script that fetches historical weather data for any city using the Open-Meteo API, prints a daily temperature summary, and plots a temperature trend chart for 14 to 7 days ago.

## Features

- Converts a city/place name into latitude and longitude using the Open-Meteo Geocoding API
- Fetches daily max, min, and mean temperatures (°C) from 14 to 7 days ago
- Displays the data in a clean `pandas` table in the terminal
- Plots and saves a temperature trend graph (`weather.png`) using `matplotlib`

## Project Structure

```text
weather-trend-analyzer/
├── .gitignore
├── README.md
├── requirements.txt
└── weather_analysis.py