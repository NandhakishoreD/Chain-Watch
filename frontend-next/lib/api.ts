import { SystemState } from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Fetch the list of available regions
 */
export async function getRegions(): Promise<string[]> {
    try {
        const response = await fetch(`${API_BASE_URL}/regions`);
        if (!response.ok) {
            throw new Error('Failed to fetch regions');
        }
        const data = await response.json();
        return data.regions || ['Shanghai', 'Rotterdam', 'Los Angeles'];
    } catch (error) {
        console.error('Error fetching regions:', error);
        // Return default regions on error
        return ['Shanghai', 'Rotterdam', 'Los Angeles'];
    }
}

/**
 * Analyze a specific region for supply chain risks
 */
export async function analyzeRegion(region: string): Promise<SystemState> {
    const response = await fetch(`${API_BASE_URL}/analyze/${encodeURIComponent(region)}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Analysis failed' }));
        throw new Error(error.detail || 'Analysis failed');
    }

    return response.json();
}

/**
 * Get the current system state
 */
export async function getCurrentState(): Promise<SystemState | null> {
    try {
        const response = await fetch(`${API_BASE_URL}/state`);
        if (!response.ok) {
            return null;
        }
        return response.json();
    } catch (error) {
        console.error('Error fetching current state:', error);
        return null;
    }
}

/**
 * Send a chat message to the AI assistant
 */
export async function sendChatMessage(message: string, history: { role: string; content: string }[]): Promise<string> {
    const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message, history }),
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Chat request failed' }));
        throw new Error(error.detail || 'Chat request failed');
    }

    const data = await response.json();
    return data.response;
}
