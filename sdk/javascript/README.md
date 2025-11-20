# AgentForge JavaScript SDK

TypeScript/JavaScript SDK for interacting with the AgentForge API.

## Installation

```bash
npm install agentforge-sdk
# or
yarn add agentforge-sdk
```

## Usage

```typescript
import AgentForgeClient from 'agentforge-sdk';

// Initialize client
const client = new AgentForgeClient('your-api-key', 'https://api.agentforge.com');

// Create an agent
const agent = await client.createAgent('My Agent', {
  description: 'A helpful assistant',
  model: 'gpt-4-turbo-preview'
});

// Execute the agent
const result = await client.executeAgent(agent.id, { input: 'Hello, world!' });

// List all agents
const agents = await client.listAgents();

// Create a workflow
const workflow = await client.createWorkflow(
  'My Workflow',
  [
    { type: 'agent', agent_id: agent.id, input: '{{input}}' },
    { type: 'transform', function: 'uppercase' }
  ],
  'A multi-step workflow'
);

// Execute the workflow
const workflowResult = await client.executeWorkflow(workflow.id, { input: 'test' });
```

## API Reference

### AgentForgeClient

Main client class for interacting with the API.

#### Methods

**Agent Methods:**
- `createAgent(name, options)` - Create a new agent
- `listAgents()` - List all agents
- `getAgent(agentId)` - Get agent details
- `updateAgent(agentId, updates)` - Update an agent
- `deleteAgent(agentId)` - Delete an agent
- `executeAgent(agentId, inputData)` - Execute an agent
- `getAgentAnalytics(agentId)` - Get agent analytics
- `getAgentExecutions(agentId, limit, offset)` - Get agent execution history

**Workflow Methods:**
- `createWorkflow(name, steps, description)` - Create a workflow
- `listWorkflows()` - List all workflows
- `getWorkflow(workflowId)` - Get workflow details
- `updateWorkflow(workflowId, updates)` - Update a workflow
- `deleteWorkflow(workflowId)` - Delete a workflow
- `executeWorkflow(workflowId, inputData)` - Execute a workflow
- `getWorkflowAnalytics(workflowId)` - Get workflow analytics
- `getWorkflowExecutions(workflowId, limit, offset)` - Get workflow execution history

## Types

```typescript
interface Agent {
  id: number;
  name: string;
  description: string;
  model: string;
  config: Record<string, any>;
  status: string;
  is_active: boolean;
}

interface Workflow {
  id: number;
  name: string;
  description: string;
  steps: Array<Record<string, any>>;
  status: string;
  is_active: boolean;
}
```
