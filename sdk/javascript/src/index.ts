/**
 * AgentForge JavaScript SDK
 */

export interface Agent {
  id: number;
  name: string;
  description: string;
  model: string;
  config: Record<string, any>;
  status: string;
  is_active: boolean;
}

export interface Workflow {
  id: number;
  name: string;
  description: string;
  steps: Array<Record<string, any>>;
  status: string;
  is_active: boolean;
}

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

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      ...options,
      headers: {
        ...this.getHeaders(),
        ...options.headers,
      },
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    return response.json();
  }

  // Agent methods
  async createAgent(
    name: string,
    options: {
      description?: string;
      model?: string;
      config?: Record<string, any>;
    } = {}
  ): Promise<Agent> {
    return this.request<Agent>('/api/v1/agents', {
      method: 'POST',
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
  }

  async executeAgent(agentId: number, inputData: Record<string, any>): Promise<any> {
    return this.request(`/api/v1/agents/${agentId}/execute`, {
      method: 'POST',
      body: JSON.stringify({ input_data: inputData }),
    });
  }

  async listAgents(): Promise<Agent[]> {
    return this.request<Agent[]>('/api/v1/agents');
  }

  async getAgent(agentId: number): Promise<Agent> {
    return this.request<Agent>(`/api/v1/agents/${agentId}`);
  }

  async updateAgent(
    agentId: number,
    updates: {
      name?: string;
      description?: string;
      model?: string;
      config?: Record<string, any>;
    }
  ): Promise<Agent> {
    return this.request<Agent>(`/api/v1/agents/${agentId}`, {
      method: 'PUT',
      body: JSON.stringify(updates),
    });
  }

  async deleteAgent(agentId: number): Promise<void> {
    return this.request<void>(`/api/v1/agents/${agentId}`, {
      method: 'DELETE',
    });
  }

  async getAgentAnalytics(agentId: number): Promise<any> {
    return this.request(`/api/v1/agents/${agentId}/analytics`);
  }

  async getAgentExecutions(
    agentId: number,
    limit: number = 10,
    offset: number = 0
  ): Promise<any[]> {
    return this.request<any[]>(
      `/api/v1/agents/${agentId}/executions?limit=${limit}&offset=${offset}`
    );
  }

  // Workflow methods
  async createWorkflow(
    name: string,
    steps: Array<Record<string, any>>,
    description: string = ''
  ): Promise<Workflow> {
    return this.request<Workflow>('/api/v1/workflows', {
      method: 'POST',
      body: JSON.stringify({
        name,
        description,
        steps,
      }),
    });
  }

  async executeWorkflow(workflowId: number, inputData: Record<string, any>): Promise<any> {
    return this.request(`/api/v1/workflows/${workflowId}/execute`, {
      method: 'POST',
      body: JSON.stringify({ input_data: inputData }),
    });
  }

  async listWorkflows(): Promise<Workflow[]> {
    return this.request<Workflow[]>('/api/v1/workflows');
  }

  async getWorkflow(workflowId: number): Promise<Workflow> {
    return this.request<Workflow>(`/api/v1/workflows/${workflowId}`);
  }

  async updateWorkflow(
    workflowId: number,
    updates: {
      name?: string;
      description?: string;
      steps?: Array<Record<string, any>>;
    }
  ): Promise<Workflow> {
    return this.request<Workflow>(`/api/v1/workflows/${workflowId}`, {
      method: 'PUT',
      body: JSON.stringify(updates),
    });
  }

  async deleteWorkflow(workflowId: number): Promise<void> {
    return this.request<void>(`/api/v1/workflows/${workflowId}`, {
      method: 'DELETE',
    });
  }

  async getWorkflowAnalytics(workflowId: number): Promise<any> {
    return this.request(`/api/v1/workflows/${workflowId}/analytics`);
  }

  async getWorkflowExecutions(
    workflowId: number,
    limit: number = 10,
    offset: number = 0
  ): Promise<any[]> {
    return this.request<any[]>(
      `/api/v1/workflows/${workflowId}/executions?limit=${limit}&offset=${offset}`
    );
  }
}

export default AgentForgeClient;

