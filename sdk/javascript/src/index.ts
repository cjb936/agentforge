/**
 * AgentForge JavaScript SDK
 */

export class AgentForgeClient {
  private apiKey: string;
  private baseUrl: string;

  constructor(apiKey: string, baseUrl: string = 'https://api.agentforge.com') {
    this.apiKey = apiKey;
    this.baseUrl = baseUrl;
  }

  private getHeaders(): HeadersInit {
    return {
      'Authorization': `Bearer ${this.apiKey}`,
      'Content-Type': 'application/json',
    };
  }

  async createAgent(
    name: string,
    options: {
      description?: string;
      model?: string;
      config?: Record<string, any>;
    } = {}
  ): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify({
        name,
        description: options.description || '',
        model: options.model || 'gpt-4-turbo-preview',
        config: options.config || {
          instructions: 'You are a helpful assistant',
          temperature: 0.7,
        },
      }),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async executeAgent(agentId: number, inputData: Record<string, any>): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents/${agentId}/execute`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify({ input_data: inputData }),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async listAgents(): Promise<any[]> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents`, {
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async getAgent(agentId: number): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents/${agentId}`, {
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }
}

export default AgentForgeClient;

