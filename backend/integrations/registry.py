"""
Integration registry
"""

from typing import Dict, Optional, Any
from integrations.base import BaseIntegration
from integrations.email import EmailIntegration
from integrations.api import APIIntegration
from integrations.database import DatabaseIntegration
from integrations.slack import SlackIntegration
from integrations.webhook import WebhookIntegration
from integrations.crm import CRMIntegration
from integrations.stripe import StripeIntegration
from integrations.github import GitHubIntegration
from integrations.googlesheets import GoogleSheetsIntegration
from integrations.airtable import AirtableIntegration
from integrations.notion import NotionIntegration
from integrations.discord import DiscordIntegration
from integrations.twitter import TwitterIntegration
from integrations.zapier import ZapierIntegration
from integrations.openai_custom import OpenAICustomIntegration
from integrations.jira import JiraIntegration
from integrations.shopify import ShopifyIntegration
from integrations.trello import TrelloIntegration
from integrations.asana import AsanaIntegration
from integrations.salesforce import SalesforceIntegration
from integrations.hubspot import HubSpotIntegration
from integrations.monday import MondayIntegration
from integrations.linear import LinearIntegration
from integrations.sendgrid import SendGridIntegration
from integrations.intercom import IntercomIntegration
from integrations.snowflake import SnowflakeIntegration
from integrations.quickbooks import QuickBooksIntegration
from integrations.mailchimp import MailchimpIntegration
from integrations.twilio import TwilioIntegration
from integrations.zoom import ZoomIntegration

class IntegrationRegistry:
    """Registry for available integrations"""
    
    def __init__(self):
        self._integrations: Dict[str, BaseIntegration] = {
            "email": EmailIntegration(),
            "api": APIIntegration(),
            "database": DatabaseIntegration(),
            "slack": SlackIntegration(),
            "webhook": WebhookIntegration(),
            "crm": CRMIntegration(),
            "stripe": StripeIntegration(),
            "github": GitHubIntegration(),
            "googlesheets": GoogleSheetsIntegration(),
            "airtable": AirtableIntegration(),
            "notion": NotionIntegration(),
            "discord": DiscordIntegration(),
            "twitter": TwitterIntegration(),
            "zapier": ZapierIntegration(),
            "openai_custom": OpenAICustomIntegration(),
            "jira": JiraIntegration(),
            "shopify": ShopifyIntegration(),
            "trello": TrelloIntegration(),
            "asana": AsanaIntegration(),
            "salesforce": SalesforceIntegration(),
            "hubspot": HubSpotIntegration(),
            "monday": MondayIntegration(),
            "linear": LinearIntegration(),
            "sendgrid": SendGridIntegration(),
            "intercom": IntercomIntegration(),
            "snowflake": SnowflakeIntegration(),
            "quickbooks": QuickBooksIntegration(),
            "mailchimp": MailchimpIntegration(),
            "twilio": TwilioIntegration(),
            "zoom": ZoomIntegration(),
        }
    
    def get(self, integration_type: str) -> Optional[BaseIntegration]:
        """Get integration by type"""
        return self._integrations.get(integration_type)
    
    def register(self, integration_type: str, integration: BaseIntegration):
        """Register a new integration"""
        self._integrations[integration_type] = integration
    
    def list(self) -> Dict[str, BaseIntegration]:
        """List all registered integrations"""
        return self._integrations.copy()

