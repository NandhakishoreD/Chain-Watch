import httpx
from typing import Optional
from backend.config import get_settings
from backend.services.weather_api import WeatherAPIClient


class PortCongestionAPIClient:
    """Client for port congestion data with real-time weather impact.
    
    Combines baseline port data with real-time weather conditions
    to provide dynamic, weather-adjusted port risk assessments.
    """

    # Port name to UNLOCODE mapping
    PORT_CODES = {
        "Shanghai": "CNSHA",
        "Rotterdam": "NLRTM",
        "Los Angeles": "USLAX",
        "Singapore": "SGSIN",
        "Hong Kong": "HKHKG",
        "Busan": "KRPUS",
    }

    # Baseline port congestion data (typical conditions)
    BASELINE_DATA = {
        "Shanghai": {
            "base_vessels": 25,
            "base_waiting_hours": 48,
            "base_congestion_index": 0.65,
            "port_capacity": "high",
        },
        "Rotterdam": {
            "base_vessels": 10,
            "base_waiting_hours": 18,
            "base_congestion_index": 0.35,
            "port_capacity": "high",
        },
        "Los Angeles": {
            "base_vessels": 35,
            "base_waiting_hours": 72,
            "base_congestion_index": 0.75,
            "port_capacity": "medium",
        },
    }

    # Weather impact factors
    WEATHER_IMPACT = {
        "wind_threshold_kmh": 40,      # High wind starts impacting operations
        "wind_critical_kmh": 60,       # Critical wind - port may close
        "rainfall_threshold_mm": 30,   # Heavy rain impacts
        "rainfall_critical_mm": 50,    # Critical rainfall
        "visibility_threshold_m": 1000, # Low visibility threshold
    }

    def __init__(self):
        self.settings = get_settings()
        self.weather_client = WeatherAPIClient()

    async def fetch_port_congestion(self, port_name: str) -> dict:
        """
        Fetch port congestion data with real-time weather impact.

        Args:
            port_name: Name of the port (e.g., "Shanghai", "Rotterdam")

        Returns:
            dict with status, source, and congestion data adjusted for weather
        """
        baseline = self.BASELINE_DATA.get(port_name)
        
        if not baseline:
            return {
                "status": "error",
                "message": f"Unknown port: {port_name}",
                "data": None,
            }

        # Fetch real-time weather for the port location
        weather_result = await self.weather_client.fetch_weather_for_region(port_name)
        
        weather_impact = self._calculate_weather_impact(weather_result)
        
        # Adjust baseline data based on weather
        adjusted_data = self._apply_weather_impact(baseline, weather_impact)
        
        return {
            "status": "ok",
            "source": "weather_enhanced",
            "weather_factor": weather_impact["factor"],
            "weather_condition": weather_impact["condition"],
            "data": {
                "vessels_at_anchorage": adjusted_data["vessels"],
                "avg_waiting_hours": adjusted_data["waiting_hours"],
                "congestion_index": adjusted_data["congestion_index"],
                "port_code": self.PORT_CODES.get(port_name),
                "weather_impact": weather_impact["description"],
            },
        }

    def _calculate_weather_impact(self, weather_result: dict) -> dict:
        """
        Calculate weather impact factor on port operations.
        
        Returns factor from 1.0 (no impact) to 2.0 (severe impact)
        """
        if weather_result.get("status") != "ok" or not weather_result.get("current"):
            return {
                "factor": 1.0,
                "condition": "unknown",
                "description": "Weather data unavailable",
            }

        current = weather_result["current"]
        wind_speed = current.get("wind_speed_kmh", 0) or 0
        rainfall = current.get("rain_1h_mm", 0) or current.get("rain_3h_mm", 0) or 0
        visibility = current.get("visibility_m", 10000) or 10000
        condition = current.get("description", "unknown")

        impact_factor = 1.0
        impact_reasons = []

        # Wind impact
        if wind_speed >= self.WEATHER_IMPACT["wind_critical_kmh"]:
            impact_factor += 0.5
            impact_reasons.append(f"Critical winds ({wind_speed:.0f} km/h)")
        elif wind_speed >= self.WEATHER_IMPACT["wind_threshold_kmh"]:
            impact_factor += 0.25
            impact_reasons.append(f"High winds ({wind_speed:.0f} km/h)")

        # Rainfall impact
        if rainfall >= self.WEATHER_IMPACT["rainfall_critical_mm"]:
            impact_factor += 0.4
            impact_reasons.append(f"Heavy rainfall ({rainfall:.0f} mm)")
        elif rainfall >= self.WEATHER_IMPACT["rainfall_threshold_mm"]:
            impact_factor += 0.2
            impact_reasons.append(f"Moderate rainfall ({rainfall:.0f} mm)")

        # Visibility impact
        if visibility < self.WEATHER_IMPACT["visibility_threshold_m"]:
            impact_factor += 0.3
            impact_reasons.append(f"Low visibility ({visibility}m)")

        # Cap the impact factor
        impact_factor = min(impact_factor, 2.0)

        if not impact_reasons:
            description = f"Weather conditions favorable ({condition})"
        else:
            description = "; ".join(impact_reasons)

        return {
            "factor": round(impact_factor, 2),
            "condition": condition,
            "description": description,
        }

    def _apply_weather_impact(self, baseline: dict, weather_impact: dict) -> dict:
        """
        Apply weather impact factor to baseline port data.
        """
        factor = weather_impact["factor"]
        
        # Weather increases congestion and delays
        adjusted_vessels = int(baseline["base_vessels"] * factor)
        adjusted_waiting = baseline["base_waiting_hours"] * factor
        adjusted_congestion = min(baseline["base_congestion_index"] * factor, 1.0)

        return {
            "vessels": adjusted_vessels,
            "waiting_hours": round(adjusted_waiting, 1),
            "congestion_index": round(adjusted_congestion, 2),
        }

    async def fetch_port_for_region(self, region: str) -> dict:
        """
        Fetch port congestion data for a named region.
        """
        return await self.fetch_port_congestion(region)
