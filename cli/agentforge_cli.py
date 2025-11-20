#!/usr/bin/env python3
"""
AgentForge CLI tool
"""

import click
import requests
import json
from typing import Optional


@click.group()
@click.option('--api-url', default='http://localhost:8000', help='API URL')
@click.option('--api-key', help='API key')
@click.pass_context
def cli(ctx, api_url, api_key):
    """AgentForge CLI - Manage your AI agents from the command line"""
    ctx.ensure_object(dict)
    ctx.obj['api_url'] = api_url
    ctx.obj['api_key'] = api_key


@cli.command()
@click.pass_context
def list_agents(ctx):
    """List all agents"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.get(f'{api_url}/api/v1/agents', headers=headers)
    
    if response.status_code == 200:
        agents = response.json()
        for agent in agents:
            click.echo(f"  {agent['id']}: {agent['name']} ({agent['status']})")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.command()
@click.argument('agent_id', type=int)
@click.option('--input', help='Input data as JSON')
@click.pass_context
def execute(ctx, agent_id, input):
    """Execute an agent"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    input_data = {}
    if input:
        input_data = json.loads(input)
    
    response = requests.post(
        f'{api_url}/api/v1/agents/{agent_id}/execute',
        headers=headers,
        json={'input_data': input_data}
    )
    
    if response.status_code == 200:
        result = response.json()
        click.echo(json.dumps(result, indent=2))
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.command()
@click.argument('name')
@click.option('--description', help='Agent description')
@click.option('--model', default='gpt-4-turbo-preview', help='LLM model')
@click.pass_context
def create_agent(ctx, name, description, model):
    """Create a new agent"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    payload = {
        'name': name,
        'description': description or '',
        'model': model,
        'config': {
            'instructions': 'You are a helpful assistant',
            'temperature': 0.7
        }
    }
    
    response = requests.post(
        f'{api_url}/api/v1/agents',
        headers=headers,
        json=payload
    )
    
    if response.status_code == 201:
        agent = response.json()
        click.echo(f"Created agent: {agent['id']} - {agent['name']}")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.command()
@click.pass_context
def status(ctx):
    """Check API status"""
    api_url = ctx.obj['api_url']
    
    try:
        response = requests.get(f'{api_url}/api/v1/health')
        if response.status_code == 200:
            health = response.json()
            click.echo(f"Status: {health.get('status', 'unknown')}")
        else:
            click.echo(f"API returned status {response.status_code}", err=True)
    except Exception as e:
        click.echo(f"Error connecting to API: {e}", err=True)


if __name__ == '__main__':
    cli()

