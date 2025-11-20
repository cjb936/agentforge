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
            click.echo(f"  {workflow['id']}: {workflow['name']}")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@workflow.command('create')
@click.argument('name')
@click.option('--description', help='Workflow description')
@click.pass_context
def create_workflow(ctx, name, description):
    """Create a new workflow"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    payload = {
        'name': name,
        'description': description or '',
        'steps': []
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


@cli.group()
def template():
    """Template management commands"""
    pass


@template.command('list')
@click.option('--category', help='Filter by category')
@click.pass_context
def list_templates(ctx, category):
    """List available templates"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    params = {}
    if category:
        params['category'] = category
    
    response = requests.get(f'{api_url}/api/v1/templates', headers=headers, params=params)
    
    if response.status_code == 200:
        templates = response.json()
        for template in templates:
            click.echo(f"  {template['id']}: {template['name']} ({template.get('category', 'N/A')})")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@template.command('create-agent')
@click.argument('template_id', type=int)
@click.argument('agent_name')
@click.pass_context
def create_agent_from_template(ctx, template_id, agent_name):
    """Create an agent from a template"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.post(
        f'{api_url}/api/v1/templates/{template_id}/create-agent',
        headers=headers,
        params={'agent_name': agent_name}
    )
    
    if response.status_code == 200:
        agent = response.json()
        click.echo(f"Created agent: {agent['id']} - {agent['name']}")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.group()
def integration():
    """Integration management commands"""
    pass


@integration.command('list')
@click.pass_context
def list_integrations(ctx):
    """List available integrations"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.get(f'{api_url}/api/v1/integrations', headers=headers)
    
    if response.status_code == 200:
        integrations = response.json()
        for integration in integrations:
            click.echo(f"  {integration.get('type', 'N/A')}: {integration.get('name', 'N/A')}")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.group()
def analytics():
    """Analytics commands"""
    pass


@analytics.command('overview')
@click.pass_context
def analytics_overview(ctx):
    """Get analytics overview"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.get(f'{api_url}/api/v1/analytics/overview', headers=headers)
    
    if response.status_code == 200:
        overview = response.json()
        click.echo(f"Total Agents: {overview.get('total_agents', 0)}")
        click.echo(f"Active Agents: {overview.get('active_agents', 0)}")
        click.echo(f"Total Executions: {overview.get('total_executions', 0)}")
        click.echo(f"Success Rate: {overview.get('success_rate', 0)}%")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@analytics.command('agent')
@click.argument('agent_id', type=int)
@click.option('--start-date', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', help='End date (YYYY-MM-DD)')
@click.pass_context
def agent_analytics(ctx, agent_id, start_date, end_date):
    """Get agent analytics"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    params = {}
    if start_date:
        params['start_date'] = start_date
    if end_date:
        params['end_date'] = end_date
    
    response = requests.get(
        f'{api_url}/api/v1/analytics/agents/{agent_id}',
        headers=headers,
        params=params
    )
    
    if response.status_code == 200:
        analytics = response.json()
        click.echo(json.dumps(analytics, indent=2))
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@cli.group()
def schedule():
    """Scheduling commands"""
    pass


@schedule.command('add')
@click.argument('agent_id', type=int)
@click.option('--type', type=click.Choice(['interval', 'cron']), required=True, help='Schedule type')
@click.option('--seconds', type=int, help='Interval in seconds (for interval type)')
@click.option('--cron', help='Cron expression (for cron type)')
@click.pass_context
def schedule_agent(ctx, agent_id, type, seconds, cron):
    """Schedule an agent"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    if type == 'interval':
        if not seconds:
            click.echo("Error: --seconds required for interval type", err=True)
            return
        schedule_config = {'seconds': seconds}
    else:
        if not cron:
            click.echo("Error: --cron required for cron type", err=True)
            return
        schedule_config = {'cron': cron}
    
    payload = {
        'schedule_type': type,
        'schedule_config': schedule_config
    }
    
    response = requests.post(
        f'{api_url}/api/v1/scheduler/agents/{agent_id}/schedule',
        headers=headers,
        json=payload
    )
    
    if response.status_code == 200:
        click.echo(f"Scheduled agent {agent_id} successfully")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


@schedule.command('remove')
@click.argument('agent_id', type=int)
@click.pass_context
def unschedule_agent(ctx, agent_id):
    """Remove agent schedule"""
    api_url = ctx.obj['api_url']
    api_key = ctx.obj['api_key']
    
    headers = {}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    
    response = requests.delete(
        f'{api_url}/api/v1/scheduler/agents/{agent_id}/schedule',
        headers=headers
    )
    
    if response.status_code == 200:
        click.echo(f"Unscheduled agent {agent_id} successfully")
    else:
        click.echo(f"Error: {response.status_code}", err=True)


if __name__ == '__main__':
    cli()

