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
@click.argument('agent_id', type=int)
@click.pass_context
def get_agent(ctx, agent_id):
    """Get agent details"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.get(f'{api_url}/api/v1/agents/{agent_id}', headers=headers)
    
    if response.status_code == 200:
        agent = response.json()
        click.echo(json.dumps(agent, indent=2))
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.command()
@click.argument('agent_id', type=int)
@click.pass_context
def delete_agent(ctx, agent_id):
    """Delete an agent"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.delete(f'{api_url}/api/v1/agents/{agent_id}', headers=headers)
    
    if response.status_code == 200:
        click.echo(f"Deleted agent {agent_id}")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.group()
def workflow():
    """Workflow management commands"""
    pass


@workflow.command('list')
@click.pass_context
def list_workflows(ctx):
    """List all workflows"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.get(f'{api_url}/api/v1/workflows', headers=headers)
    
    if response.status_code == 200:
        workflows = response.json()
        for workflow in workflows:
            click.echo(f"  {workflow['id']}: {workflow['name']} ({workflow['status']})")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@workflow.command('create')
@click.argument('name')
@click.option('--description', help='Workflow description')
@click.option('--steps', help='Workflow steps as JSON array')
@click.pass_context
def create_workflow(ctx, name, description, steps):
    """Create a new workflow"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    steps_data = []
    if steps:
        steps_data = json.loads(steps)
    
    payload = {
        'name': name,
        'description': description or '',
        'steps': steps_data
    }
    
    response = requests.post(
        f'{api_url}/api/v1/workflows',
        headers=headers,
        json=payload
    )
    
    if response.status_code == 201:
        workflow = response.json()
        click.echo(f"Created workflow: {workflow['id']} - {workflow['name']}")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@workflow.command('execute')
@click.argument('workflow_id', type=int)
@click.option('--input', help='Input data as JSON')
@click.pass_context
def execute_workflow(ctx, workflow_id, input):
    """Execute a workflow"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    input_data = {}
    if input:
        input_data = json.loads(input)
    
    response = requests.post(
        f'{api_url}/api/v1/workflows/{workflow_id}/execute',
        headers=headers,
        json={'input_data': input_data}
    )
    
    if response.status_code == 200:
        result = response.json()
        click.echo(json.dumps(result, indent=2))
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@workflow.command('get')
@click.argument('workflow_id', type=int)
@click.pass_context
def get_workflow(ctx, workflow_id):
    """Get workflow details"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.get(f'{api_url}/api/v1/workflows/{workflow_id}', headers=headers)
    
    if response.status_code == 200:
        workflow = response.json()
        click.echo(json.dumps(workflow, indent=2))
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.group()
def integration():
    """Integration management commands"""
    pass


@integration.command('list')
@click.pass_context
def list_integrations(ctx):
    """List all integrations"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.get(f'{api_url}/api/v1/integrations', headers=headers)
    
    if response.status_code == 200:
        integrations = response.json()
        for integration in integrations:
            status = 'connected' if integration.get('is_connected') else 'disconnected'
            click.echo(f"  {integration['name']}: {status}")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@integration.command('connect')
@click.argument('name')
@click.option('--config', help='Configuration as JSON')
@click.pass_context
def connect_integration(ctx, name, config):
    """Connect an integration"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    config_data = {}
    if config:
        config_data = json.loads(config)
    
    payload = {
        'name': name,
        'config': config_data
    }
    
    response = requests.post(
        f'{api_url}/api/v1/integrations/connect',
        headers=headers,
        json=payload
    )
    
    if response.status_code == 200:
        click.echo(f"Connected integration: {name}")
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

