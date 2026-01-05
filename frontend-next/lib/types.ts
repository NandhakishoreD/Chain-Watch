// Risk level type
export type RiskLevel = 'Low' | 'Medium' | 'High' | null;

// News risk data
export interface NewsRisk {
  severity: number;
  event_type: string;
  summary: string;
  sources: string[];
}

// Weather risk data
export interface WeatherRisk {
  severity: number;
  temperature_c: number | null;
  wind_speed_kmh: number | null;
  rainfall_mm: number | null;
  details: string;
}

// Port risk data
export interface PortRisk {
  severity: number;
  congestion_level: 'low' | 'moderate' | 'high' | 'critical';
  vessel_queue: number | null;
  avg_delay_hours: number | null;
  details: string;
}

// Breakdown for aggregated risk
export interface RiskBreakdownItem {
  severity: number;
  weight: number;
  contribution: number;
}

// Aggregated risk data
export interface AggregatedRisk {
  risk_score: number;
  risk_level: RiskLevel;
  breakdown: {
    [key: string]: RiskBreakdownItem;
  };
}

// System state
export interface SystemState {
  region: string;
  timestamp: string;
  news_risk: NewsRisk | null;
  weather_risk: WeatherRisk | null;
  port_risk: PortRisk | null;
  aggregated_risk: AggregatedRisk | null;
  explanation: string | null;
}

// Chat message
export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}
