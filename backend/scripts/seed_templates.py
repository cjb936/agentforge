"""
Seed database with example agent templates
"""

import asyncio
from core.database import AsyncSessionLocal, init_db
from models.template import AgentTemplate


async def seed_templates():
    """Seed example templates"""
    await init_db()
    
    async with AsyncSessionLocal() as db:
        templates = [
            {
                "name": "Customer Support Bot",
                "description": "AI agent for handling customer support inquiries",
                "category": "customer-support",
                "agent_config": {
                    "model": "gpt-4-turbo-preview",
                    "temperature": "0.7",
                    "instructions": "You are a helpful customer support agent. Be friendly, professional, and aim to resolve customer issues quickly."
                },
                "workflow_steps": [
                    {
                        "type": "llm",
                        "prompt": "Analyze this customer inquiry: {{customer_message}}",
                        "output_key": "analysis"
                    },
                    {
                        "type": "llm",
                        "prompt": "Generate a helpful response based on: {{analysis}}",
                        "output_key": "response"
                    }
                ],
                "required_integrations": [],
                "tags": ["support", "customer-service", "chatbot"],
                "is_public": True,
                "author": "system"
            },
            {
                "name": "Email Summarizer",
                "description": "Summarizes long emails into concise bullet points",
                "category": "automation",
                "agent_config": {
                    "model": "gpt-4-turbo-preview",
                    "temperature": "0.3",
                    "instructions": "Summarize emails concisely, highlighting key points and action items."
                },
                "workflow_steps": [
                    {
                        "type": "llm",
                        "prompt": "Summarize this email in bullet points:\n\n{{email_content}}",
                        "output_key": "summary"
                    }
                ],
                "required_integrations": ["email"],
                "tags": ["email", "summarization", "productivity"],
                "is_public": True,
                "author": "system"
            },
            {
                "name": "Data Analyzer",
                "description": "Analyzes data and generates insights",
                "category": "data-analysis",
                "agent_config": {
                    "model": "gpt-4-turbo-preview",
                    "temperature": "0.5",
                    "instructions": "Analyze data and provide actionable insights with clear explanations."
                },
                "workflow_steps": [
                    {
                        "type": "integration",
                        "integration_type": "database",
                        "action": "query",
                        "params": {
                            "query": "{{sql_query}}"
                        },
                        "output_key": "data"
                    },
                    {
                        "type": "llm",
                        "prompt": "Analyze this data and provide insights:\n\n{{data}}",
                        "output_key": "insights"
                    }
                ],
                "required_integrations": ["database"],
                "tags": ["data", "analysis", "insights"],
                "is_public": True,
                "author": "system"
            },
            {
                "name": "Content Generator",
                "description": "Generates blog posts, articles, and marketing content",
                "category": "content-generation",
                "agent_config": {
                    "model": "gpt-4-turbo-preview",
                    "temperature": "0.8",
                    "instructions": "Create engaging, well-structured content that is informative and compelling."
                },
                "workflow_steps": [
                    {
                        "type": "llm",
                        "prompt": "Write a {{content_type}} about {{topic}} with the following requirements: {{requirements}}",
                        "output_key": "content"
                    }
                ],
                "required_integrations": [],
                "tags": ["content", "writing", "marketing"],
                "is_public": True,
                "author": "system"
            },
            {
                "name": "Notification Agent",
                "description": "Sends notifications via multiple channels",
                "category": "notifications",
                "agent_config": {
                    "model": "gpt-3.5-turbo",
                    "temperature": "0.7",
                    "instructions": "Format notifications clearly and concisely."
                },
                "workflow_steps": [
                    {
                        "type": "llm",
                        "prompt": "Format this notification message: {{notification_data}}",
                        "output_key": "formatted_message"
                    },
                    {
                        "type": "integration",
                        "integration_type": "email",
                        "action": "send",
                        "params": {
                            "to": "{{recipient}}",
                            "subject": "{{subject}}",
                            "body": "{{formatted_message}}"
                        }
                    }
                ],
                "required_integrations": ["email"],
                "tags": ["notifications", "alerts", "communication"],
                "is_public": True,
                "author": "system"
            }
        ]
        
        for template_data in templates:
            template = AgentTemplate(**template_data)
            db.add(template)
        
        await db.commit()
        print(f"✅ Seeded {len(templates)} agent templates")


if __name__ == "__main__":
    asyncio.run(seed_templates())

