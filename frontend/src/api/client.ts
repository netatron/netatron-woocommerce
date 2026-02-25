import { API_BASE_URL, STORE_ID } from '../config';
import { ActionResponse } from '../types/action';

export async function executeCommand(command: string): Promise<ActionResponse> {
  const response = await fetch(`${API_BASE_URL}/actions/execute`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      store_id: STORE_ID,
      command: command.trim(),
    }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}
