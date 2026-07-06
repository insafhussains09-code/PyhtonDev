#!/usr/bin/env python3
"""WeatherWizard: A simple CLI weather app for current weather, forecast, and detailed conditions."""

from __future__ import annotations

import importlib
import json
import os
import ssl
import sys
import tkinter as tk
import urllib.error as urllib_error
import urllib.request as urllib_request
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from typing import Any, Dict, List, Optional

try:
    import certifi
except ImportError:  # pragma: no cover
    certifi = None

requests = None
try:
    requests = importlib.import_module("requests")
except ImportError:  # pragma: no cover
    requests = None

APP_NAME = "WeatherWizard"
FAVORITES_FILE = os.path.join(os.path.dirname(__file__), "weather_favorites.txt")
WTTR_URL = "https://wttr.in/{location}?format=j1"


def build_ssl_context() -> ssl.SSLContext:
    context = ssl.create_default_context()
    if certifi is not None:
        context.load_verify_locations(cafile=certifi.where())
    return context


def fetch_weather_data(location: str) -> Optional[Dict[str, Any]]:
    location = location.strip() or "New York"
    url = WTTR_URL.format(location=location.replace(" ", "+"))

    try:
        if requests is not None:
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            return response.json()

        ssl_context = build_ssl_context()
        with urllib_request.urlopen(url, timeout=15, context=ssl_context) as response:
            return json.loads(response.read().decode("utf-8"))

    except Exception as exc:
        print(f"\nUnable to fetch weather for '{location}'. {exc}")
        return None


def get_location_name(data: Dict[str, Any]) -> str:
    nearest_area = data.get("nearest_area")
    if nearest_area and isinstance(nearest_area, list):
        area_name = nearest_area[0].get("areaName")
        if area_name and isinstance(area_name, list):
            return area_name[0].get("value", "Unknown location")
    return "Unknown location"


def get_current_condition(data: Dict[str, Any]) -> Dict[str, Any]:
    current = data.get("current_condition")
    if isinstance(current, list) and current:
        return current[0]
    return {}


def display_current_weather(data: Dict[str, Any], unit: str = "C") -> None:
    current = get_current_condition(data)
    location_name = get_location_name(data)

    temperature = current.get("temp_C") if unit == "C" else current.get("temp_F")
    feels_like = current.get("FeelsLikeC") if unit == "C" else current.get("FeelsLikeF")
    weather_desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")
    humidity = current.get("humidity", "N/A")
    pressure = current.get("pressure")
    wind_speed = current.get("windspeedKmph") if unit == "C" else current.get("windspeedMiles")
    wind_dir = current.get("winddir16Point", "N/A")
    visibility = current.get("visibility", "N/A")

    print(f"\n=== Current Weather for {location_name} ===")
    print(f"Temperature: {temperature} °{unit}")
    print(f"Feels Like: {feels_like} °{unit}")
    print(f"Condition: {weather_desc}")
    print(f"Humidity: {humidity}%")
    print(f"Pressure: {pressure} hPa")
    print(f"Wind: {wind_speed} {'km/h' if unit == 'C' else 'mph'} {wind_dir}")
    print(f"Visibility: {visibility} km")


def display_forecast(data: Dict[str, Any], days: int = 3, unit: str = "C") -> None:
    weather_days = data.get("weather", [])[:days]
    if not weather_days:
        print("No forecast information is available.")
        return

    print(f"\n=== {days}-Day Forecast ===")
    for day in weather_days:
        date = day.get("date", "Unknown")
        avg_temp = day.get("avgtempC") if unit == "C" else day.get("avgtempF")
        max_temp = day.get("maxtempC") if unit == "C" else day.get("maxtempF")
        min_temp = day.get("mintempC") if unit == "C" else day.get("mintempF")
        daily_desc = day.get("hourly", [{}])[0].get("weatherDesc", [{}])[0].get("value", "N/A")

        print(f"\nDate: {date}")
        print(f"Average Temperature: {avg_temp} °{unit}")
        print(f"High: {max_temp} °{unit}, Low: {min_temp} °{unit}")
        print(f"Condition: {daily_desc}")


def display_detailed_report(data: Dict[str, Any], unit: str = "C") -> None:
    current = get_current_condition(data)

    humidity = current.get("humidity", "N/A")
    pressure = current.get("pressure", "N/A")
    dew_point = current.get("DewPointC") if unit == "C" else current.get("DewPointF")
    uv_index = current.get("uvIndex", "N/A")
    chance_of_rain = data.get("weather", [{}])[0].get("hourly", [{}])[0].get("chanceofrain", "N/A")
    cloud_cover = current.get("cloudcover", "N/A")

    print("\n=== Weather Details ===")
    print(f"Humidity: {humidity}%")
    print(f"Pressure: {pressure} hPa")
    print(f"Dew Point: {dew_point} °{unit}")
    print(f"UV Index: {uv_index}")
    print(f"Chance of Rain: {chance_of_rain}%")
    print(f"Cloud Cover: {cloud_cover}%")


def display_sun_times(data: Dict[str, Any]) -> None:
    weather_days = data.get("weather", [])
    if not weather_days:
        print("No sunrise and sunset information is available.")
        return

    print("\n=== Sunrise & Sunset Times ===")
    for index, day in enumerate(weather_days[:3], start=1):
        astronomy = day.get("astronomy", [{}])[0]
        date = day.get("date", "Unknown")
        sunrise = astronomy.get("sunrise", "N/A")
        sunset = astronomy.get("sunset", "N/A")
        moonrise = astronomy.get("moonrise", "N/A")
        moonset = astronomy.get("moonset", "N/A")

        print(f"\nDay {index}: {date}")
        print(f"Sunrise: {sunrise}")
        print(f"Sunset: {sunset}")
        print(f"Moonrise: {moonrise}")
        print(f"Moonset: {moonset}")


def save_favorite(location: str) -> None:
    location = location.strip()
    if not location:
        print("Cannot save an empty location.")
        return

    favorites = load_favorites()
    if location in favorites:
        print(f"'{location}' is already in your favorites.")
        return

    favorites.append(location)
    try:
        with open(FAVORITES_FILE, "w", encoding="utf-8") as file:
            file.write("\n".join(favorites))
        print(f"Saved '{location}' as a favorite location.")
    except OSError as exc:
        print(f"Unable to save favorite: {exc}")


def load_favorites() -> List[str]:
    if not os.path.exists(FAVORITES_FILE):
        return []

    try:
        with open(FAVORITES_FILE, "r", encoding="utf-8") as file:
            return [line.strip() for line in file if line.strip()]
    except OSError:
        return []


def choose_location() -> Optional[str]:
    favorites = load_favorites()
    if favorites:
        print("\nFavorites:")
        for index, location in enumerate(favorites, start=1):
            print(f"  {index}. {location}")
        print("  0. Enter a new location")

        choice = input("Choose a favorite or enter 0: ").strip()
        if choice.isdigit():
            choice_index = int(choice)
            if choice_index == 0:
                return input("Enter a city, region, or country: ").strip()
            if 1 <= choice_index <= len(favorites):
                return favorites[choice_index - 1]

    return input("Enter a city, region, or country: ").strip()


def prompt_unit() -> str:
    while True:
        unit = input("Choose units (C)elsius or (F)ahrenheit [C/F]: ").strip().upper()
        if unit in {"C", "F"}:
            return unit
        print("Please choose C or F.")


def print_banner() -> None:
    print("=" * 48)
    print(f"{APP_NAME:^48}")
    print("A command-line weather application with current conditions, forecast, and favorites.")
    print("=" * 48)


def format_weather_summary(data: Dict[str, Any], unit: str = "C") -> str:
    if not data:
        return "No weather data available."

    current = get_current_condition(data)
    location_name = get_location_name(data)
    temperature = current.get("temp_C") if unit == "C" else current.get("temp_F")
    feels_like = current.get("FeelsLikeC") if unit == "C" else current.get("FeelsLikeF")
    weather_desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")
    humidity = current.get("humidity", "N/A")
    pressure = current.get("pressure", "N/A")
    wind_speed = current.get("windspeedKmph") if unit == "C" else current.get("windspeedMiles")
    wind_dir = current.get("winddir16Point", "N/A")

    return (
        f"Location: {location_name}\n"
        f"Temperature: {temperature} °{unit}\n"
        f"Feels Like: {feels_like} °{unit}\n"
        f"Condition: {weather_desc}\n"
        f"Humidity: {humidity}%\n"
        f"Pressure: {pressure} hPa\n"
        f"Wind: {wind_speed} {'km/h' if unit == 'C' else 'mph'} {wind_dir}"
    )


class WeatherWizardApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("680x520")
        self.root.minsize(620, 480)
        self.root.configure(padx=16, pady=16)

        self.location_var = tk.StringVar(value="Chennai")
        self.unit_var = tk.StringVar(value="C")
        self.build_ui()

    def build_ui(self) -> None:
        ttk.Label(self.root, text=APP_NAME, font=("Helvetica", 18, "bold")).grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 12)
        )
        ttk.Label(self.root, text="Location:").grid(row=1, column=0, sticky="w")

        location_entry = ttk.Entry(self.root, textvariable=self.location_var, width=38)
        location_entry.grid(row=1, column=1, sticky="ew", padx=(6, 8))

        ttk.Button(self.root, text="Get Weather", command=self.get_weather).grid(
            row=1, column=2, sticky="ew"
        )

        ttk.Label(self.root, text="Units:").grid(row=2, column=0, sticky="w", pady=(8, 0))
        unit_box = ttk.Combobox(
            self.root,
            textvariable=self.unit_var,
            values=["C", "F"],
            state="readonly",
            width=8,
        )
        unit_box.grid(row=2, column=1, sticky="w", padx=(6, 8), pady=(8, 0))

        ttk.Button(self.root, text="Save Favorite", command=self.save_favorite_location).grid(
            row=2, column=2, sticky="ew", pady=(8, 0)
        )

        self.result_box = ScrolledText(self.root, wrap=tk.WORD, height=18, font=("Consolas", 11))
        self.result_box.grid(row=3, column=0, columnspan=3, sticky="nsew", pady=(14, 0))
        self.result_box.insert(tk.END, "Enter a location and click Get Weather to see the forecast.")

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(3, weight=1)

    def get_weather(self) -> None:
        location = self.location_var.get().strip() or "New York"
        data = fetch_weather_data(location)
        self.result_box.delete("1.0", tk.END)

        if data is None:
            self.result_box.insert(tk.END, f"Unable to fetch weather for '{location}'.")
            return

        self.result_box.insert(tk.END, format_weather_summary(data, self.unit_var.get()))

    def save_favorite_location(self) -> None:
        location = self.location_var.get().strip()
        if not location:
            messagebox.showwarning("Missing location", "Please enter a location first.")
            return

        save_favorite(location)
        messagebox.showinfo("Saved", f"'{location}' was saved to your favorites.")


def run_cli() -> int:
    print_banner()
    unit = prompt_unit()

    while True:
        print("\nMain Menu:")
        print("  1. Current weather")
        print("  2. 3-day forecast")
        print("  3. Weather details")
        print("  4. Sunrise & sunset")
        print("  5. Save favorite location")
        print("  6. Show favorites")
        print("  7. Change units")
        print("  0. Exit")

        choice = input("Select an option: ").strip()

        if choice == "0":
            print("Goodbye!")
            return 0

        if choice == "7":
            unit = prompt_unit()
            continue

        if choice == "6":
            favorites = load_favorites()
            if favorites:
                print("\nSaved Favorites:")
                for location in favorites:
                    print(f"  - {location}")
            else:
                print("\nNo favorite locations saved yet.")
            continue

        if choice not in {"1", "2", "3", "4", "5"}:
            print("Invalid choice. Please enter a number from 0 to 7.")
            continue

        location = choose_location()
        if not location:
            print("Location is required.")
            continue

        data = fetch_weather_data(location)
        if data is None:
            continue

        if choice == "1":
            display_current_weather(data, unit)
        elif choice == "2":
            display_forecast(data, days=3, unit=unit)
        elif choice == "3":
            display_detailed_report(data, unit)
        elif choice == "4":
            display_sun_times(data)
        elif choice == "5":
            save_favorite(location)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in {"--cli", "-c"}:
        return run_cli()

    root = tk.Tk()
    WeatherWizardApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
