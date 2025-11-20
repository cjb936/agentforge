# AgentForge API Documentation

## Base URL

- **Development**: `http://localhost:8000/api/v1`
- **Production**: `https://api.agentforge.com/api/v1`

## Authentication

All API requests (except login/register) require authentication via JWT token.

### Get Token

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Using Token

Include the token in the Authorization header:

```http
Authorization: Bearer YOUR_TOKEN_HERE
```

## Endpoints

### Agents

#### List Agents
```http
GET /api/v1/agents?skip=0&limit=100&status_filter=active
```

#### Get Agent
```http
GET /api/v1/agents/{agent_id}
```

#### Create Agent
```http
POST /api/v1/agents
Content-Type: application/json

{
  "name": "Customer Support Bot",
  "description": "Handles customer inquiries",
  "model": "gpt-4-turbo-preview",
  "config": {
    "instructions": "Be helpful and friendly"
  },
  "triggers": [],
  "integrations": []
}
```

#### Update Agent
```http
PATCH /api/v1/agents/{agent_id}
Content-Type: application/json

{
  "name": "Updated Name",
  "is_active": true
}
```

#### Execute Agent
```http
POST /api/v1/agents/{agent_id}/execute
Content-Type: application/json

{
  "input": "Hello, I need help with my order"
}
```

#### Delete Agent
```http
DELETE /api/v1/agents/{agent_id}
```

### Workflows

#### List Workflows
```http
GET /api/v1/workflows?skip=0&limit=100
```

#### Get Workflow
```http
GET /api/v1/workflows/{workflow_id}
```

#### Create Workflow
```http
POST /api/v1/workflows
Content-Type: application/json

{
  "name": "Customer Onboarding",
  "description": "Automated customer onboarding process",
  "steps": [
    {
      "type": "llm",
      "prompt": "Welcome {{customer_name}}!",
      "model": "gpt-4-turbo-preview",
      "output_key": "welcome_message"
    },
    {
      "type": "integration",
      "integration_type": "email",
      "action": "send",
      "params": {
        "to": "{{customer_email}}",
        "subject": "Welcome!",
        "body": "{{welcome_message}}"
      }
    }
  ],
  "variables": {},
  "conditions": []
}
```

### Integrations

#### List Integrations
```http
GET /api/v1/integrations?type_filter=email
```

#### Get Integration Types
```http
GET /api/v1/integrations/types
```

#### Create Integration
```http
POST /api/v1/integrations
Content-Type: application/json

{
  "name": "Gmail Integration",
  "type": "email",
  "config": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "username": "user@gmail.com",
    "password": "encrypted_password"
  }
}
```

### Analytics

#### Get Overview
```http
GET /api/v1/analytics/overview?days=30
```

#### Get Execution Analytics
```http
GET /api/v1/analytics/executions?days=30&agent_id=1
```

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message here"
}
```

**Status Codes:**
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `404` - Not Found
- `500` - Internal Server Error

## Rate Limiting

- **Default**: 60 requests per minute per user
- **Headers**: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`

## Interactive Documentation

Visit `/api/docs` for interactive Swagger UI documentation when the server is running.

