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

  async updateAgent(
    agentId: number,
    updates: {
      name?: string;
      description?: string;
      model?: string;
      config?: Record<string, any>;
    }
  ): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents/${agentId}`, {
      method: 'PUT',
      headers: this.getHeaders(),
      body: JSON.stringify(updates),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async deleteAgent(agentId: number): Promise<void> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents/${agentId}`, {
      method: 'DELETE',
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }
  }

  async getAgentExecutions(agentId: number, limit = 10, offset = 0): Promise<any[]> {
    const response = await fetch(
      `${this.baseUrl}/api/v1/agents/${agentId}/executions?limit=${limit}&offset=${offset}`,
      {
        headers: this.getHeaders(),
      }
    );

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async createWorkflow(
    name: string,
    steps: any[],
    description = ''
  ): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/workflows`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify({
        name,
        description,
        steps,
      }),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async listWorkflows(): Promise<any[]> {
    const response = await fetch(`${this.baseUrl}/api/v1/workflows`, {
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async getWorkflow(workflowId: number): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/workflows/${workflowId}`, {
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async executeWorkflow(workflowId: number, inputData: Record<string, any>): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/workflows/${workflowId}/execute`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify({ input_data: inputData }),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async listTemplates(category?: string): Promise<any[]> {
    const url = category
      ? `${this.baseUrl}/api/v1/templates?category=${category}`
      : `${this.baseUrl}/api/v1/templates`;
    
    const response = await fetch(url, {
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async createAgentFromTemplate(templateId: number, agentName: string): Promise<any> {
    const response = await fetch(
      `${this.baseUrl}/api/v1/templates/${templateId}/create-agent?agent_name=${agentName}`,
      {
        method: 'POST',
        headers: this.getHeaders(),
      }
    );

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async getAnalyticsOverview(): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/analytics/overview`, {
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async getAgentAnalytics(
    agentId: number,
    startDate?: string,
    endDate?: string
  ): Promise<any> {
    const params = new URLSearchParams();
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);

    const response = await fetch(
      `${this.baseUrl}/api/v1/analytics/agents/${agentId}?${params.toString()}`,
      {
        headers: this.getHeaders(),
      }
    );

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async listIntegrations(): Promise<any[]> {
    const response = await fetch(`${this.baseUrl}/api/v1/integrations`, {
      headers: this.getHeaders(),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async scheduleAgent(
    agentId: number,
    scheduleType: string,
    scheduleConfig: Record<string, any>
  ): Promise<any> {
    const response = await fetch(
      `${this.baseUrl}/api/v1/scheduler/agents/${agentId}/schedule`,
      {
        method: 'POST',
        headers: this.getHeaders(),
        body: JSON.stringify({
          schedule_type: scheduleType,
          schedule_config: scheduleConfig,
        }),
      }
    );

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  async unscheduleAgent(agentId: number): Promise<void> {
    const response = await fetch(
      `${this.baseUrl}/api/v1/scheduler/agents/${agentId}/schedule`,
      {
        method: 'DELETE',
        headers: this.getHeaders(),
      }
    );

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }
  }
}

export default AgentForgeClient;

