# AgentForge - Integrations Guide

## Available Integrations

### Email Integration

Send and receive emails via SMTP/IMAP.

**Configuration:**
```json
{
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "username": "your-email@gmail.com",
  "password": "your-app-password"
}
```

**Actions:**
- `send`: Send an email
- `read`: Read emails from inbox

**Example Usage in Workflow:**
```json
{
  "type": "integration",
  "integration_type": "email",
  "action": "send",
  "params": {
    "to": "customer@example.com",
    "subject": "Welcome!",
    "body": "Thank you for signing up!"
  }
}
```

### REST API Integration

Make HTTP requests to any REST API.

**Configuration:**
```json
{
  "base_url": "https://api.example.com",
  "headers": {
    "Authorization": "Bearer token"
  }
}
```

**Actions:**
- `request`: Make HTTP request (GET, POST, PUT, DELETE, etc.)

**Example Usage:**
```json
{
  "type": "integration",
  "integration_type": "api",
  "action": "request",
  "params": {
    "method": "POST",
    "url": "https://api.example.com/users",
    "headers": {
      "Content-Type": "application/json"
    },
    "body": {
      "name": "John Doe",
      "email": "john@example.com"
    }
  }
}
```

### Database Integration

Query and modify databases.

**Configuration:**
```json
{
  "connection_string": "postgresql://user:pass@host:5432/dbname"
}
```

**Actions:**
- `query`: Execute SELECT query
- `insert`: Insert data
- `update`: Update data

**Example Usage:**
```json
{
  "type": "integration",
  "integration_type": "database",
  "action": "query",
  "params": {
    "connection_string": "postgresql://...",
    "query": "SELECT * FROM users WHERE email = :email",
    "params": {
      "email": "user@example.com"
    }
  }
}
```

## Creating Custom Integrations

### Step 1: Create Integration Class

```python
from integrations.base import BaseIntegration

class MyIntegration(BaseIntegration):
    async def execute(self, action: str, params: dict) -> any:
        if action == "my_action":
            return await self._my_action(params)
        else:
            raise ValueError(f"Unknown action: {action}")
    
    async def _my_action(self, params: dict):
        # Implementation here
        return {"success": True, "result": "..."}
    
    def get_available_actions(self) -> list:
        return [
            {
                "id": "my_action",
                "name": "My Action",
                "description": "Does something",
                "params": {
                    "param1": "string",
                    "param2": "number"
                }
            }
        ]
```

### Step 2: Register Integration

```python
from integrations.registry import IntegrationRegistry

registry = IntegrationRegistry()
registry.register("my_integration", MyIntegration())
```

## Integration Best Practices

1. **Error Handling**: Always handle errors gracefully
2. **Rate Limiting**: Respect API rate limits
3. **Authentication**: Securely store credentials
4. **Logging**: Log all integration calls
5. **Testing**: Test integrations thoroughly
6. **Documentation**: Document all actions and parameters

## Common Integration Patterns

### Sequential API Calls

```json
{
  "steps": [
    {
      "type": "integration",
      "integration_type": "api",
      "action": "request",
      "params": {
        "method": "GET",
        "url": "https://api.example.com/data"
      },
      "output_key": "api_response"
    },
    {
      "type": "llm",
      "prompt": "Analyze this data: {{api_response}}",
      "output_key": "analysis"
    },
    {
      "type": "integration",
      "integration_type": "email",
      "action": "send",
      "params": {
        "to": "team@example.com",
        "subject": "Analysis Complete",
        "body": "{{analysis}}"
      }
    }
  ]
}
```

### Conditional Logic

```json
{
  "steps": [
    {
      "type": "integration",
      "integration_type": "database",
      "action": "query",
      "params": {
        "query": "SELECT COUNT(*) FROM orders WHERE status = 'pending'"
      },
      "output_key": "pending_count"
    },
    {
      "type": "condition",
      "condition": "state.pending_count > 10",
      "output_key": "needs_attention"
    },
    {
      "type": "integration",
      "integration_type": "email",
      "action": "send",
      "params": {
        "to": "manager@example.com",
        "subject": "Alert: High Pending Orders",
        "body": "There are {{pending_count}} pending orders"
      },
      "condition": "state.needs_attention == true"
    }
  ]
}
```

## Integration Marketplace

Future: Share and discover integrations created by the community.

## Support

For integration issues:
- Check integration logs
- Review API documentation
- Test integration independently
- Contact support@agentforge.com

