#!/usr/bin/env python3
"""
Weather Monitor Script
Fetches current weather data from Open-Meteo API for multiple cities
and logs to CSV.
"""

import requests
import csv
import json
from datetime import datetime

# City coordinates
cities = {
    "Buenos Aires": {"lat": -34.61, "lon": -58.38},
    "Chicago": {"lat": 41.88, "lon": -87.63},
    "Tokyo": {"lat": 35.68, "lon": 139.69}
}

def fetch_weather(city_name, lat, lon):
    """Fetch weather data from Open-Meteo API."""
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {
            "city": city_name,
            "temperature_c": data["current_weather"]["temperature"],
            "windspeed": data["current_weather"]["windspeed"]
        }
    except Exception as e:
        print(f"Error fetching {city_name}: {e}")
        return None

def main():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Weather Monitor - {timestamp}")
    print("=" * 50)
    
    results = []
    
    for city_name, coords in cities.items():
        print(f"Fetching {city_name}...")
        weather = fetch_weather(city_name, coords["lat"], coords["lon"])
        if weather:
            results.append({
                "timestamp": timestamp,
                "city": weather["city"],
                "temperature_c": weather["temperature_c"],
                "windspeed": weather["windspeed"]
            })
            print(f"  Temp: {weather['temperature_c']}°C | Wind: {weather['windspeed']} km/h")
    
    # Write to CSV
    csv_path = "exports/weather_log.csv"
    file_exists = False
    try:
        with open(csv_path, 'r') as f:
            file_exists = True
    except FileNotFoundError:
        pass
    
    with open(csv_path, 'a', newline='') as csvfile:
        fieldnames = ['timestamp', 'city', 'temperature_c', 'windspeed']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        if not file_exists:
            writer.writeheader()
        
        for row in results:
            writer.writerow(row)
    
    print(f"\nData saved to {csv_path}")
    print(f"Records written: {len(results)}")

if __name__ == "__main__":
    main()
