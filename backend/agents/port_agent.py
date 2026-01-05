from backend.agents.base import BaseAgent
from backend.services.port_api import PortCongestionAPIClient
from backend.models.schemas import PortRiskOutput


class PortAgent(BaseAgent):
    """Agent for assessing port congestion risks using weather-enhanced data."""

    # Congestion index thresholds for severity mapping
    CONGESTION_THRESHOLDS = [
        (0.8, 5, "critical"),   # >= 80% congestion
        (0.6, 4, "high"),       # >= 60% congestion
        (0.4, 3, "moderate"),   # >= 40% congestion
        (0.2, 2, "low"),        # >= 20% congestion
    ]

    def __init__(self):
        super().__init__(name="Port Risk Agent")
        self.port_client = PortCongestionAPIClient()

    def _calculate_severity(
        self,
        congestion_index: float,
        vessels_at_anchorage: int,
        avg_waiting_hours: float,
    ) -> tuple[int, str]:
        """
        Calculate severity score based on congestion metrics.

        Returns:
            tuple of (severity_score, congestion_level)
        """
        severity = 1
        congestion_level = "low"

        for threshold, sev, level in self.CONGESTION_THRESHOLDS:
            if congestion_index >= threshold:
                severity = sev
                congestion_level = level
                break

        # Adjust based on vessel queue
        if vessels_at_anchorage >= 50:
            severity = max(severity, 5)
            congestion_level = "critical"
        elif vessels_at_anchorage >= 35:
            severity = max(severity, 4)
            if severity >= 4:
                congestion_level = "high"

        # Adjust based on waiting time
        if avg_waiting_hours >= 96:
            severity = max(severity, 5)
            congestion_level = "critical"
        elif avg_waiting_hours >= 72:
            severity = max(severity, 4)
            if severity >= 4:
                congestion_level = "high"

        return severity, congestion_level

    async def run(self, region: str) -> dict:
        """
        Assess port congestion risk using weather-enhanced real-time data.

        Args:
            region: Region to analyze

        Returns:
            dict with PortRiskOutput fields
        """
        port_result = await self.port_client.fetch_port_for_region(region)

        if port_result["status"] != "ok" or not port_result.get("data"):
            return PortRiskOutput(
                congestion_level="unknown",
                severity=1,
                details=f"Unable to fetch port data for {region}.",
                vessel_queue=None,
                avg_delay_hours=None,
            ).model_dump()

        data = port_result["data"]
        weather_factor = port_result.get("weather_factor", 1.0)
        weather_condition = port_result.get("weather_condition", "unknown")

        vessels = data.get("vessels_at_anchorage", 0)
        waiting_hours = data.get("avg_waiting_hours", 0)
        congestion_index = data.get("congestion_index", 0)
        weather_impact = data.get("weather_impact", "")

        # Calculate severity
        severity, congestion_level = self._calculate_severity(
            congestion_index, vessels, waiting_hours
        )

        # Build detailed description with weather context
        details = (
            f"Port of {region} - Real-time weather-adjusted analysis. "
            f"Current conditions: {weather_condition}. "
        )
        
        if weather_factor > 1.0:
            details += f"Weather impact: {weather_impact}. "
            details += f"Adjusted vessel queue: {vessels} ships. "
            details += f"Estimated delay: {waiting_hours:.0f} hours. "
        else:
            details += (
                f"Vessel queue: {vessels} ships at anchorage. "
                f"Average waiting time: {waiting_hours:.0f} hours. "
            )

        # Add severity context
        if severity >= 5:
            details += "CRITICAL: Major delays expected. Consider alternative routes."
        elif severity >= 4:
            details += "Significant delays expected for incoming cargo."
        elif severity >= 3:
            details += "Some delays possible for cargo operations."
        else:
            details += "Port operating normally."

        return PortRiskOutput(
            congestion_level=congestion_level,
            severity=severity,
            details=details,
            vessel_queue=vessels,
            avg_delay_hours=round(waiting_hours, 1),
        ).model_dump()
