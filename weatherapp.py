#!/usr/bin/env python3
"""WeatherWizard: A polished weather app with animated scenes and multi-location views."""

from __future__ import annotations

import importlib
import json
import os
import ssl
import sys
import tkinter as tk
import urllib.error as urllib_error
import urllib.request as urllib_request
from datetime import datetime
from tkinter import messagebox, ttk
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
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "weather_history.txt")
WTTR_URL = "https://wttr.in/{location}?format=j1"
DEFAULT_LOCATIONS = ["New York", "London", "Mumbai", "Sydney", "Tokyo", "Dubai"]


def get_clock_text(now: Optional[datetime] = None) -> str:
    current_time = now or datetime.now()
    return current_time.strftime("%H:%M:%S")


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


def get_weather_theme(condition: str) -> Dict[str, Any]:
    text = (condition or "").lower()

    if any(keyword in text for keyword in ["thunder", "storm", "lightning"]):
        return {
            "icon": "storm",
            "background": "#2a3550",
            "description": "stormy skies",
            "accent": "#f5c542",
        }
    if any(keyword in text for keyword in ["snow", "blizzard", "sleet"]):
        return {
            "icon": "snow",
            "background": "#dbeafe",
            "description": "snowy weather",
            "accent": "#eff6ff",
        }
    if any(keyword in text for keyword in ["rain", "drizzle", "shower"]):
        return {
            "icon": "rain",
            "background": "#4b6a8b",
            "description": "rainy weather",
            "accent": "#88a7c7",
        }
    if any(keyword in text for keyword in ["cloud", "overcast", "mist", "fog", "haze"]):
        return {
            "icon": "cloud",
            "background": "#6b7280",
            "description": "cloudy weather",
            "accent": "#e5e7eb",
        }
    if any(keyword in text for keyword in ["clear", "sunny", "bright"]):
        return {
            "icon": "sun",
            "background": "#8ec5ff",
            "description": "sunny weather",
            "accent": "#ffd166",
        }

    return {
        "icon": "cloud",
        "background": "#5b7c99",
        "description": "changing skies",
        "accent": "#dbeafe",
    }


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


def load_search_history() -> List[str]:
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return [line.strip() for line in file if line.strip()]
    except OSError:
        return []


def save_search_history(history: List[str]) -> None:
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            file.write("\n".join(history))
    except OSError:
        return


def update_search_history(history: List[str], location: str, max_entries: int = 8) -> List[str]:
    cleaned = location.strip()
    if not cleaned:
        return history

    normalized = cleaned.lower()
    updated = [entry for entry in history if entry.lower() != normalized]
    updated.insert(0, cleaned)
    return updated[:max_entries]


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


def format_primary_summary(data: Dict[str, Any], unit: str = "C") -> str:
    if not data:
        return "No weather data available."

    current = get_current_condition(data)
    temperature = current.get("temp_C") if unit == "C" else current.get("temp_F")
    feels_like = current.get("FeelsLikeC") if unit == "C" else current.get("FeelsLikeF")
    weather_desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")
    humidity = current.get("humidity", "N/A")
    wind_speed = current.get("windspeedKmph") if unit == "C" else current.get("windspeedMiles")
    wind_dir = current.get("winddir16Point", "N/A")
    visibility = current.get("visibility", "N/A")

    return (
        f"{get_location_name(data)} • {temperature}°{unit} • {weather_desc}\n"
        f"Feels like {feels_like}°{unit} • Humidity {humidity}% • Wind {wind_speed} {('km/h' if unit == 'C' else 'mph')} {wind_dir}\n"
        f"Visibility {visibility} km"
    )


def format_forecast_strip(data: Dict[str, Any], unit: str = "C") -> str:
    if not data:
        return "Forecast unavailable"

    items: List[str] = []
    for day in data.get("weather", [])[:4]:
        date = day.get("date", "")
        avg_temp = day.get("avgtempC") if unit == "C" else day.get("avgtempF")
        desc = day.get("hourly", [{}])[0].get("weatherDesc", [{}])[0].get("value", "N/A")
        items.append(f"{date}: {avg_temp}°{unit} {desc}")
    return " | ".join(items) if items else "Forecast unavailable"


class WeatherSceneCanvas(tk.Canvas):
    def __init__(self, master: tk.Misc, width: int, height: int, theme: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(master, width=width, height=height, highlightthickness=0, bd=0)
        self.width = width
        self.height = height
        self.theme = theme or get_weather_theme("Clear")
        self.clouds: List[Dict[str, Any]] = []
        self.particles: List[Dict[str, Any]] = []
        self._build_scene()
        self._animate()

    def _build_scene(self) -> None:
        self.delete("all")
        self.configure(bg=self.theme["background"])
        self.create_rectangle(0, 0, self.width, self.height, fill=self.theme["background"], outline="")

        if self.theme["icon"] == "sun":
            self.create_oval(self.width - 160, 20, self.width - 40, 140, fill="#ffd166", outline="")
        elif self.theme["icon"] == "moon":
            self.create_oval(self.width - 160, 20, self.width - 40, 140, fill="#fef3c7", outline="")

        self.clouds = [
            {"x": 70, "y": 50, "speed": 0.7},
            {"x": 220, "y": 90, "speed": 0.5},
            {"x": 320, "y": 40, "speed": 0.9},
        ]
        self.particles = []
        if self.theme["icon"] == "rain":
            for _ in range(30):
                self.particles.append({"x": 20 + _ * 12, "y": 10 + _ * 6, "speed": 6 + (_ % 5)})
        elif self.theme["icon"] == "snow":
            for _ in range(24):
                self.particles.append({"x": 20 + _ * 16, "y": 6 + _ * 8, "speed": 1.2 + (_ % 3) * 0.3})
        elif self.theme["icon"] == "storm":
            for _ in range(20):
                self.particles.append({"x": 20 + _ * 14, "y": 10 + _ * 8, "speed": 5 + (_ % 3)})

    def _animate(self) -> None:
        self.delete("all")
        self.create_rectangle(0, 0, self.width, self.height, fill=self.theme["background"], outline="")

        if self.theme["icon"] == "sun":
            self.create_oval(self.width - 160, 20, self.width - 40, 140, fill="#ffd166", outline="")
        elif self.theme["icon"] == "moon":
            self.create_oval(self.width - 160, 20, self.width - 40, 140, fill="#fef3c7", outline="")

        for cloud in self.clouds:
            cloud["x"] += cloud["speed"]
            if cloud["x"] > self.width + 80:
                cloud["x"] = -120
            self.create_oval(cloud["x"], cloud["y"], cloud["x"] + 70, cloud["y"] + 40, fill="#f8fafc", outline="")
            self.create_oval(cloud["x"] + 20, cloud["y"] - 10, cloud["x"] + 80, cloud["y"] + 30, fill="#f8fafc", outline="")
            self.create_oval(cloud["x"] + 40, cloud["y"], cloud["x"] + 100, cloud["y"] + 35, fill="#f8fafc", outline="")

        if self.theme["icon"] == "rain":
            for particle in self.particles:
                particle["y"] += particle["speed"]
                if particle["y"] > self.height + 20:
                    particle["y"] = -10
                self.create_line(particle["x"], particle["y"], particle["x"] + 4, particle["y"] + 14, fill="#dbeafe", width=2)
        elif self.theme["icon"] == "snow":
            for particle in self.particles:
                particle["y"] += particle["speed"]
                particle["x"] += 0.2
                if particle["y"] > self.height + 20:
                    particle["y"] = -10
                self.create_oval(particle["x"], particle["y"], particle["x"] + 5, particle["y"] + 5, fill="#ffffff", outline="")
        elif self.theme["icon"] == "storm":
            for particle in self.particles:
                particle["y"] += particle["speed"]
                if particle["y"] > self.height + 20:
                    particle["y"] = -10
                self.create_line(particle["x"], particle["y"], particle["x"] + 4, particle["y"] + 14, fill="#fef3c7", width=2)
                if particle["y"] % 8 == 0:
                    self.create_line(particle["x"] + 4, particle["y"] - 10, particle["x"] + 18, particle["y"] - 28, fill="#ffd166", width=3)

        self.after(80, self._animate)

    def update_theme(self, theme: Dict[str, Any]) -> None:
        self.theme = theme
        self._build_scene()


class WeatherWizardApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1040x760")
        self.root.minsize(900, 640)
        self.root.configure(bg="#07111f")

        self.location_var = tk.StringVar(value="Chennai")
        self.unit_var = tk.StringVar(value="C")
        self.theme_mode = "dark"
        self.theme_label = tk.StringVar(value="☀ Light mode")
        self.clock_var = tk.StringVar(value="00:00:00")
        self.weather_cache: Dict[str, Dict[str, Any]] = {}
        self.default_locations = list(DEFAULT_LOCATIONS)
        self.search_history = load_search_history()
        self.build_ui()
        self.refresh_weather()
        self.start_clock()

    def build_ui(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#07111f")
        style.configure("Card.TFrame", background="#142033")
        style.configure("TLabel", background="#07111f", foreground="#f8fafc")
        style.configure("TButton", padding=6)

        top_frame = ttk.Frame(self.root, padding=16)
        top_frame.pack(fill="x")

        ttk.Label(top_frame, text=APP_NAME, font=("Helvetica", 22, "bold")).pack(anchor="w")
        ttk.Label(
            top_frame,
            text="View multiple cities at once with animated weather scenes that react to each condition.",
            font=("Helvetica", 10),
        ).pack(anchor="w", pady=(4, 4))
        ttk.Label(top_frame, textvariable=self.clock_var, font=("Helvetica", 12, "bold")).pack(anchor="w", pady=(0, 10))

        controls = ttk.Frame(top_frame)
        controls.pack(fill="x")

        ttk.Label(controls, text="Location:").grid(row=0, column=0, sticky="w")
        location_entry = ttk.Entry(controls, textvariable=self.location_var, width=28)
        location_entry.grid(row=0, column=1, padx=(8, 8), pady=4)

        ttk.Button(controls, text="Check Weather", command=self.refresh_weather).grid(row=0, column=2, padx=(0, 8))
        ttk.Button(controls, text="Save Favorite", command=self.save_favorite_location).grid(row=0, column=3)

        ttk.Label(controls, text="Units:").grid(row=1, column=0, sticky="w", pady=(6, 0))
        unit_box = ttk.Combobox(
            controls,
            textvariable=self.unit_var,
            values=["C", "F"],
            state="readonly",
            width=8,
        )
        unit_box.grid(row=1, column=1, sticky="w", padx=(8, 8), pady=(6, 0))
        ttk.Button(controls, text="Refresh All", command=self.refresh_weather).grid(row=1, column=2, sticky="w", pady=(6, 0))
        ttk.Button(controls, textvariable=self.theme_label, command=self.toggle_theme).grid(row=1, column=3, sticky="w", pady=(6, 0))

        main_panel = ttk.Frame(self.root, padding=(16, 0, 16, 16))
        main_panel.pack(fill="both", expand=True)

        self.scene_frame = ttk.Frame(main_panel, padding=8)
        self.scene_frame.pack(fill="x")

        self.scene_canvas = WeatherSceneCanvas(self.scene_frame, width=760, height=260)
        self.scene_canvas.pack(fill="x")

        self.summary_var = tk.StringVar(value="Loading weather...")
        ttk.Label(self.scene_frame, textvariable=self.summary_var, font=("Helvetica", 11), wraplength=720).pack(anchor="w", pady=(10, 0))
        self.details_var = tk.StringVar(value="")
        ttk.Label(self.scene_frame, textvariable=self.details_var, font=("Helvetica", 10), wraplength=720).pack(anchor="w")
        self.forecast_var = tk.StringVar(value="")
        ttk.Label(self.scene_frame, textvariable=self.forecast_var, font=("Helvetica", 9), wraplength=720).pack(anchor="w", pady=(6, 0))

        self.cards_frame = ttk.Frame(main_panel)
        self.cards_frame.pack(fill="both", expand=True, pady=(12, 0))

        bottom_panel = ttk.Frame(main_panel)
        bottom_panel.pack(fill="x")

        self.history_panel = ttk.Frame(bottom_panel, padding=(0, 0, 8, 0))
        self.history_panel.pack(side="left", fill="x", expand=True)
        ttk.Label(self.history_panel, text="Recent searches", font=("Helvetica", 12, "bold")).pack(anchor="w")
        self.history_box = tk.Listbox(self.history_panel, height=6, exportselection=False)
        self.history_box.pack(fill="x", pady=(6, 0))
        self.history_box.bind("<<ListboxSelect>>", self.on_history_select)

        self.favorites_panel = ttk.Frame(bottom_panel, padding=(8, 0, 0, 0))
        self.favorites_panel.pack(side="right", fill="y")
        ttk.Label(self.favorites_panel, text="Favorites", font=("Helvetica", 12, "bold")).pack(anchor="w")
        self.favorites_box = tk.Listbox(self.favorites_panel, height=6, exportselection=False, width=20)
        self.favorites_box.pack(fill="y", pady=(6, 0))
        self.favorites_box.bind("<<ListboxSelect>>", self.on_favorite_select)
        self._refresh_history_box()
        self._refresh_favorites_box()

    def refresh_weather(self) -> None:
        location = self.location_var.get().strip() or "New York"
        self.search_history = update_search_history(self.search_history, location)
        save_search_history(self.search_history)
        self._refresh_history_box()

        locations = [location] + [loc for loc in self.default_locations if loc != location]

        for item in self.cards_frame.winfo_children():
            item.destroy()

        self.weather_cache = {}
        for city in locations[:6]:
            data = fetch_weather_data(city)
            if data is None:
                continue
            self.weather_cache[city] = data

        if not self.weather_cache:
            self.summary_var.set("Unable to load weather right now.")
            return

        self._render_primary(location)
        self._render_cards(locations)

    def _render_primary(self, location: str) -> None:
        data = self.weather_cache.get(location)
        if data is None:
            data = next(iter(self.weather_cache.values()))
            location = next(iter(self.weather_cache.keys()))

        current = get_current_condition(data)
        weather_desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")
        temp = current.get("temp_C") if self.unit_var.get() == "C" else current.get("temp_F")
        theme = get_weather_theme(weather_desc)
        self.scene_canvas.update_theme(theme)
        self.summary_var.set(f"{get_location_name(data)} • {temp}°{self.unit_var.get()} • {weather_desc}")
        self.details_var.set(format_primary_summary(data, self.unit_var.get()))
        self.forecast_var.set(format_forecast_strip(data, self.unit_var.get()))

    def _render_cards(self, locations: List[str]) -> None:
        columns = 3
        for index, city in enumerate(locations[:6]):
            data = self.weather_cache.get(city)
            if data is None:
                continue

            current = get_current_condition(data)
            weather_desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")
            temp = current.get("temp_C") if self.unit_var.get() == "C" else current.get("temp_F")
            theme = get_weather_theme(weather_desc)

            card = ttk.Frame(self.cards_frame, padding=10, style="Card.TFrame")
            card.grid(row=index // columns, column=index % columns, padx=8, pady=8, sticky="nsew")

            canvas = WeatherSceneCanvas(card, width=240, height=110, theme=theme)
            canvas.pack(fill="x")
            ttk.Label(card, text=city, font=("Helvetica", 12, "bold"), foreground="#f8fafc").pack(anchor="w", pady=(6, 0))
            ttk.Label(card, text=f"{temp}°{self.unit_var.get()} • {weather_desc}", foreground="#dbeafe").pack(anchor="w")

            card.bind("<Button-1>", lambda _, target=city: self._select_city(target))
            canvas.bind("<Button-1>", lambda _, target=city: self._select_city(target))

        self.cards_frame.columnconfigure(0, weight=1)
        self.cards_frame.columnconfigure(1, weight=1)
        self.cards_frame.columnconfigure(2, weight=1)

    def _refresh_history_box(self) -> None:
        self.history_box.delete(0, tk.END)
        for entry in self.search_history:
            self.history_box.insert(tk.END, entry)
        self._apply_theme()

    def _refresh_favorites_box(self) -> None:
        self.favorites_box.delete(0, tk.END)
        for entry in load_favorites():
            self.favorites_box.insert(tk.END, entry)
        self._apply_theme()

    def on_history_select(self, _event: Any) -> None:
        selection = self.history_box.curselection()
        if not selection:
            return
        city = self.history_box.get(selection[0])
        self.location_var.set(city)
        self.refresh_weather()

    def on_favorite_select(self, _event: Any) -> None:
        selection = self.favorites_box.curselection()
        if not selection:
            return
        city = self.favorites_box.get(selection[0])
        self.location_var.set(city)
        self.refresh_weather()

    def toggle_theme(self) -> None:
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"
        self.theme_label.set("☀ Light mode" if self.theme_mode == "dark" else "🌙 Dark mode")
        self._apply_theme()

    def _apply_theme(self) -> None:
        if self.theme_mode == "dark":
            bg = "#07111f"
            fg = "#f8fafc"
            card = "#142033"
            accent = "#dbeafe"
        else:
            bg = "#f5f7fb"
            fg = "#0f172a"
            card = "#ffffff"
            accent = "#334155"

        self.root.configure(bg=bg)
        style = ttk.Style(self.root)
        style.configure("TFrame", background=bg)
        style.configure("Card.TFrame", background=card)
        style.configure("TLabel", background=bg, foreground=fg)
        style.configure("TButton", padding=6)
        style.map("TButton", foreground=[("active", accent), ("!disabled", fg)])
        self.history_box.configure(bg=card, fg=fg, selectbackground="#60a5fa", selectforeground="#ffffff")
        self.favorites_box.configure(bg=card, fg=fg, selectbackground="#60a5fa", selectforeground="#ffffff")
        self.summary_var.set(self.summary_var.get())

    def start_clock(self) -> None:
        self.clock_var.set(get_clock_text())
        self.root.after(1000, self.start_clock)

    def _select_city(self, city: str) -> None:
        self.location_var.set(city)
        self.refresh_weather()

    def save_favorite_location(self) -> None:
        location = self.location_var.get().strip()
        if not location:
            messagebox.showwarning("Missing location", "Please enter a location first.")
            return

        save_favorite(location)
        self._refresh_favorites_box()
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

    try:
        root = tk.Tk()
    except Exception as exc:
        print(f"Unable to open the GUI window: {exc}")
        print("Starting the terminal version instead.")
        return run_cli()

    WeatherWizardApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
