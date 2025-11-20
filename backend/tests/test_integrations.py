"""
Integration tests for integrations
"""

import pytest
from integrations.registry import IntegrationRegistry
from integrations.base import BaseIntegration


@pytest.fixture
def registry():
    """Fixture for integration registry"""
    return IntegrationRegistry()


@pytest.mark.asyncio
async def test_slack_integration(registry):
    """Test Slack integration"""
    slack = registry.get("slack")
    
    assert slack is not None
    assert isinstance(slack, BaseIntegration)
    actions = slack.get_available_actions()
    assert len(actions) > 0
    assert isinstance(actions, list)
    assert any(a["id"] == "send_message" for a in actions)
    # Verify action structure
    send_message_action = next(a for a in actions if a["id"] == "send_message")
    assert "name" in send_message_action
    assert "description" in send_message_action
    assert "params" in send_message_action


@pytest.mark.asyncio
async def test_email_integration(registry):
    """Test Email integration"""
    email = registry.get("email")
    
    assert email is not None
    assert isinstance(email, BaseIntegration)
    actions = email.get_available_actions()
    assert len(actions) > 0
    assert isinstance(actions, list)


@pytest.mark.asyncio
async def test_github_integration(registry):
    """Test GitHub integration"""
    github = registry.get("github")
    
    assert github is not None
    assert isinstance(github, BaseIntegration)
    actions = github.get_available_actions()
    assert len(actions) > 0
    # Verify GitHub has expected actions
    action_ids = [a["id"] for a in actions]
    assert "create_issue" in action_ids
    assert "list_issues" in action_ids


@pytest.mark.asyncio
async def test_stripe_integration(registry):
    """Test Stripe integration"""
    stripe = registry.get("stripe")
    
    assert stripe is not None
    assert isinstance(stripe, BaseIntegration)
    actions = stripe.get_available_actions()
    assert len(actions) > 0
    # Verify Stripe has expected actions
    action_ids = [a["id"] for a in actions]
    assert "create_customer" in action_ids
    assert "create_payment_intent" in action_ids


@pytest.mark.asyncio
async def test_all_integrations_registered(registry):
    """Test that all integrations are registered"""
    integrations = registry.list()
    
    expected_integrations = [
        "email", "slack", "github", "stripe", "notion",
        "discord", "twitter", "jira", "shopify", "trello",
        "asana", "salesforce", "hubspot", "monday", "linear",
        "sendgrid", "api", "database", "webhook", "crm",
        "googlesheets", "airtable", "zapier", "openai_custom"
    ]
    
    for integration_name in expected_integrations:
        assert integration_name in integrations, f"{integration_name} not registered"
        integration = integrations[integration_name]
        assert isinstance(integration, BaseIntegration), f"{integration_name} is not a BaseIntegration"


@pytest.mark.asyncio
async def test_all_integrations_have_actions(registry):
    """Test that all integrations have available actions"""
    integrations = registry.list()
    
    for name, integration in integrations.items():
        actions = integration.get_available_actions()
        assert isinstance(actions, list), f"{name} actions is not a list"
        assert len(actions) > 0, f"{name} has no available actions"
        
        # Verify action structure
        for action in actions:
            assert "id" in action, f"{name} action missing 'id'"
            assert "name" in action, f"{name} action missing 'name'"
            assert isinstance(action["id"], str), f"{name} action id is not a string"


@pytest.mark.asyncio
async def test_integration_get_returns_none_for_invalid(registry):
    """Test that get() returns None for invalid integration types"""
    invalid = registry.get("nonexistent_integration")
    assert invalid is None


@pytest.mark.asyncio
async def test_integration_registry_list_returns_dict(registry):
    """Test that list() returns a dictionary"""
    integrations = registry.list()
    assert isinstance(integrations, dict)
    assert len(integrations) > 0
