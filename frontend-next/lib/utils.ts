/**
 * Get color based on severity level (1-5)
 */
export function getSeverityColor(severity: number): string {
    if (severity <= 1.5) return '#10b981'; // Green - low risk
    if (severity <= 2.5) return '#22c55e'; // Light green - low-medium
    if (severity <= 3.5) return '#f59e0b'; // Orange - medium risk
    if (severity <= 4.5) return '#ef4444'; // Red - high risk
    return '#dc2626'; // Dark red - critical risk
}

/**
 * Get color for risk level
 */
export function getRiskLevelColor(level: 'Low' | 'Medium' | 'High' | null): string {
    switch (level) {
        case 'Low':
            return '#10b981';
        case 'Medium':
            return '#f59e0b';
        case 'High':
            return '#ef4444';
        default:
            return '#64748b';
    }
}

/**
 * Format timestamp to readable date
 */
export function formatTimestamp(timestamp: string): string {
    try {
        const date = new Date(timestamp);
        return date.toLocaleString();
    } catch {
        return timestamp;
    }
}

/**
 * Clamp a number between min and max
 */
export function clamp(value: number, min: number, max: number): number {
    return Math.min(Math.max(value, min), max);
}
