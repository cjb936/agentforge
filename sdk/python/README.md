# AgentForge Python SDK

Python SDK for interacting with the AgentForge API.

## Installation

```bash
pip install -e .
```

## Usage

```python
from agentforge import AgentForgeClient

# Initialize client
client = AgentForgeClient(api_key="your-api-key", base_url="https://api.agentforge.com")

# Create an agent
agent = client.create_agent(
    name="My Agent",
    description="A helpful assistant",
    model="gpt-4-turbo-preview"
)

# Execute the agent
result = agent.execute({"input": "Hello, world!"})

# List all agents
agents = client.list_agents()

# Create a workflow
workflow = client.create_workflow(
    name="My Workflow",
    description="A multi-step workflow",
    steps=[
        {"type": "agent", "agent_id": agent.id, "input": "{{input}}"},
        {"type": "transform", "function": "uppercase"}
    ]
)

# Execute the workflow
result = workflow.execute({"input": "test"})
```

## API Reference

### AgentForgeClient

Main client class for interacting with the API.

#### Methods

- `create_agent(name, description, model, config)` - Create a new agent
- `list_agents()` - List all agents
- `get_agent(agent_id)` - Get agent details
- `update_agent(agent_id, ...)` - Update an agent
- `delete_agent(agent_id)` - Delete an agent
- `execute_agent(agent_id, input_data)` - Execute an agent
- `create_workflow(name, steps, description)` - Create a workflow
- `list_workflows()` - List all workflows
- `get_workflow(workflow_id)` - Get workflow details
- `update_workflow(workflow_id, ...)` - Update a workflow
- `delete_workflow(workflow_id)` - Delete a workflow
- `execute_workflow(workflow_id, input_data)` - Execute a workflow

### Agent

Agent class representing an AI agent.

#### Methods

- `execute(input_data)` - Execute the agent
- `update(...)` - Update agent properties
- `delete()` - Delete the agent
- `get_analytics()` - Get analytics
- `get_executions(limit, offset)` - Get execution history

### Workflow

Workflow class representing a multi-step workflow.

#### Methods

- `execute(input_data)` - Execute the workflow
- `update(...)` - Update workflow properties
- `delete()` - Delete the workflow
- `get_analytics()` - Get analytics
- `get_executions(limit, offset)` - Get execution history
- `add_step(step)` - Add a step to the workflow
- `remove_step(step_index)` - Remove a step from the workflow
