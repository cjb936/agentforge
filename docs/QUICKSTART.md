# AgentForge - Quick Start Guide

## Prerequisites

- Docker and Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.11+ (for local backend development)
- PostgreSQL 15+ (if running database locally)
- Redis 7+ (if running Redis locally)

## Quick Start with Docker

### 1. Clone and Setup

```bash
cd agentforge
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Redis (port 6379)
- Backend API (port 8000)
- Frontend (port 3000)

### 3. Initialize Database

```bash
docker-compose exec backend python -c "from core.database import init_db; import asyncio; asyncio.run(init_db())"
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs

## Local Development

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Set environment variables:
```bash
export DATABASE_URL="postgresql://agentforge:password@localhost:5432/agentforge"
export REDIS_URL="redis://localhost:6379/0"
export SECRET_KEY="your-secret-key"
export OPENAI_API_KEY="your-key"
```

Run the backend:
```bash
uvicorn main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Creating Your First Agent

1. **Login**: Use the login page (default credentials can be set up)
2. **Create Agent**: Click "Create Agent" on the Agents page
3. **Configure**: 
   - Name: "Customer Support Bot"
   - Description: "Handles customer inquiries"
   - Model: GPT-4 Turbo
4. **Activate**: Click "Activate" to start the agent
5. **Execute**: Use the API or UI to execute the agent

## API Usage Example

```bash
# Get auth token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# Create an agent
curl -X POST http://localhost:8000/api/v1/agents \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Agent",
    "description": "An AI agent",
    "model": "gpt-4-turbo-preview"
  }'

# Execute an agent
curl -X POST http://localhost:8000/api/v1/agents/1/execute \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"input": "Hello, world!"}'
```

## Next Steps

- Read the [Business Plan](./BUSINESS_PLAN.md)
- Explore the [API Documentation](http://localhost:8000/api/docs)
- Check out [Integration Examples](./INTEGRATIONS.md)
- Review [Deployment Guide](./DEPLOYMENT.md)

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database credentials

### Redis Connection Issues
- Ensure Redis is running
- Check REDIS_URL in .env

### API Key Issues
- Ensure OPENAI_API_KEY or ANTHROPIC_API_KEY is set
- Verify API keys are valid

### Frontend Not Loading
- Check backend is running on port 8000
- Verify CORS settings in backend config
- Check browser console for errors

## Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/agentforge/issues)
- Documentation: [docs/](./)
- Email: support@agentforge.com

