import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("weatherapp", Path(__file__).with_name("weatherapp.py"))
weatherapp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(weatherapp)


class WeatherThemeTests(unittest.TestCase):
    def test_clear_weather_uses_sunny_theme(self) -> None:
        theme = weatherapp.get_weather_theme("Clear")
        self.assertEqual(theme["icon"], "sun")
        self.assertIn("sun", theme["description"])

    def test_rain_weather_uses_rain_theme(self) -> None:
        theme = weatherapp.get_weather_theme("Light rain")
        self.assertEqual(theme["icon"], "rain")
        self.assertEqual(theme["background"], "#4b6a8b")

    def test_update_search_history_keeps_recent_entries(self) -> None:
        history = weatherapp.update_search_history([], "London")
        self.assertEqual(history, ["London"])
        history = weatherapp.update_search_history(["London", "Paris"], "London")
        self.assertEqual(history[0], "London")
        self.assertEqual(len(history), 2)

    def test_clock_text_uses_hour_minute_second_format(self) -> None:
        now = weatherapp.datetime(2026, 7, 29, 14, 5, 9)
        self.assertEqual(weatherapp.get_clock_text(now), "14:05:09")

    def test_primary_summary_includes_humidity_and_wind_details(self) -> None:
        data = {
            "nearest_area": [{"areaName": [{"value": "London"}]}],
            "current_condition": [{
                "temp_C": 22,
                "FeelsLikeC": 24,
                "weatherDesc": [{"value": "Clear"}],
                "humidity": 60,
                "windspeedKmph": 18,
                "winddir16Point": "NW",
                "visibility": 10,
            }],
        }
        summary = weatherapp.format_primary_summary(data, "C")
        self.assertIn("Humidity 60%", summary)
        self.assertIn("Wind 18 km/h NW", summary)

    def test_forecast_strip_formats_days(self) -> None:
        data = {
            "weather": [
                {"date": "2026-07-29", "avgtempC": 28, "hourly": [{"weatherDesc": [{"value": "Clear"}]}]},
                {"date": "2026-07-30", "avgtempC": 26, "hourly": [{"weatherDesc": [{"value": "Rain"}]}]},
            ]
        }
        forecast = weatherapp.format_forecast_strip(data, "C")
        self.assertIn("2026-07-29: 28°C Clear", forecast)
        self.assertIn("2026-07-30: 26°C Rain", forecast)


if __name__ == "__main__":
    unittest.main()
