"""
ITSM Client - Generic interface for ITSM platform integration
"""
import requests
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class ITSMClient:
    """Base class for ITSM platform integration"""
    
    def __init__(self, api_url: str, api_token: str, auth_type: str = 'token'):
        self.api_url = api_url.rstrip('/')
        self.api_token = api_token
        self.auth_type = auth_type
        self.session = requests.Session()
        self._setup_auth()
    
    def _setup_auth(self):
        """Setup authentication for API requests"""
        if self.auth_type == 'token':
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_token}',
                'Content-Type': 'application/json'
            })
        elif self.auth_type == 'basic':
            # For basic auth, api_token should be 'username:password'
            from requests.auth import HTTPBasicAuth
            username, password = self.api_token.split(':', 1)
            self.session.auth = HTTPBasicAuth(username, password)
    
    def fetch_tickets(self, filters: Optional[Dict] = None) -> List[Dict]:
        """
        Fetch tickets from ITSM platform
        Override this method in platform-specific implementations
        """
        raise NotImplementedError("Subclass must implement fetch_tickets()")
    
    def normalize_ticket(self, raw_ticket: Dict) -> Dict:
        """
        Normalize ITSM ticket data to internal schema
        Override this method in platform-specific implementations
        """
        raise NotImplementedError("Subclass must implement normalize_ticket()")
    
    def sync_tickets(self, filters: Optional[Dict] = None) -> tuple:
        """
        Fetch and normalize tickets from ITSM platform
        Returns: (list of normalized tickets, error message)
        """
        try:
            raw_tickets = self.fetch_tickets(filters)
            normalized_tickets = [self.normalize_ticket(t) for t in raw_tickets]
            return normalized_tickets, None
        except Exception as e:
            logger.error(f"Error syncing tickets: {str(e)}")
            return None, str(e)


class ServiceNowClient(ITSMClient):
    """ServiceNow-specific ITSM client"""
    
    def fetch_tickets(self, filters: Optional[Dict] = None) -> List[Dict]:
        """Fetch tickets from ServiceNow"""
        try:
            endpoint = f"{self.api_url}/api/now/table/incident"
            
            params = {
                'sysparm_limit': filters.get('limit', 100) if filters else 100
            }
            
            # Add filters
            if filters:
                query_parts = []
                if 'status' in filters:
                    query_parts.append(f"state={filters['status']}")
                if 'priority' in filters:
                    query_parts.append(f"priority={filters['priority']}")
                if 'created_after' in filters:
                    query_parts.append(f"sys_created_on>={filters['created_after']}")
                
                if query_parts:
                    params['sysparm_query'] = '^'.join(query_parts)
            
            response = self.session.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data.get('result', [])
            
        except Exception as e:
            logger.error(f"Error fetching ServiceNow tickets: {str(e)}")
            raise
    
    def normalize_ticket(self, raw_ticket: Dict) -> Dict:
        """Normalize ServiceNow ticket to internal schema"""
        # ServiceNow field mapping
        priority_map = {
            '1': 'critical',
            '2': 'high',
            '3': 'medium',
            '4': 'low',
            '5': 'low'
        }
        
        status_map = {
            '1': 'new',
            '2': 'in_progress',
            '3': 'in_progress',
            '4': 'pending',
            '6': 'resolved',
            '7': 'closed'
        }
        
        return {
            'ticket_id': raw_ticket.get('number'),
            'ticket_type': 'incident',  # ServiceNow incident table
            'priority': priority_map.get(raw_ticket.get('priority', '3'), 'medium'),
            'severity': None,  # Map if available
            'service_name': raw_ticket.get('business_service', {}).get('value'),
            'affected_system': raw_ticket.get('cmdb_ci', {}).get('value'),
            'description': raw_ticket.get('short_description'),
            'status': status_map.get(raw_ticket.get('state', '1'), 'new'),
            'created_time': raw_ticket.get('sys_created_on'),
            'updated_time': raw_ticket.get('sys_updated_on'),
            'assigned_group': raw_ticket.get('assignment_group', {}).get('value'),
            'assigned_engineer': raw_ticket.get('assigned_to', {}).get('value'),
            'source_system': 'servicenow',
            'external_url': f"{self.api_url}/incident.do?sys_id={raw_ticket.get('sys_id')}"
        }


class JiraClient(ITSMClient):
    """Jira-specific ITSM client"""
    
    def fetch_tickets(self, filters: Optional[Dict] = None) -> List[Dict]:
        """Fetch issues from Jira"""
        try:
            endpoint = f"{self.api_url}/rest/api/2/search"
            
            # Build JQL query
            jql_parts = []
            if filters:
                if 'status' in filters:
                    jql_parts.append(f"status = '{filters['status']}'")
                if 'priority' in filters:
                    jql_parts.append(f"priority = '{filters['priority']}'")
                if 'created_after' in filters:
                    jql_parts.append(f"created >= '{filters['created_after']}'")
            
            jql = ' AND '.join(jql_parts) if jql_parts else 'project is not EMPTY'
            
            params = {
                'jql': jql,
                'maxResults': filters.get('limit', 100) if filters else 100
            }
            
            response = self.session.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data.get('issues', [])
            
        except Exception as e:
            logger.error(f"Error fetching Jira tickets: {str(e)}")
            raise
    
    def normalize_ticket(self, raw_ticket: Dict) -> Dict:
        """Normalize Jira issue to internal schema"""
        fields = raw_ticket.get('fields', {})
        
        priority_map = {
            'Highest': 'critical',
            'High': 'high',
            'Medium': 'medium',
            'Low': 'low',
            'Lowest': 'low'
        }
        
        status_map = {
            'Open': 'new',
            'In Progress': 'in_progress',
            'Waiting': 'pending',
            'Resolved': 'resolved',
            'Closed': 'closed'
        }
        
        issue_type = fields.get('issuetype', {}).get('name', '').lower()
        ticket_type = 'incident' if 'incident' in issue_type else 'request'
        
        return {
            'ticket_id': raw_ticket.get('key'),
            'ticket_type': ticket_type,
            'priority': priority_map.get(fields.get('priority', {}).get('name'), 'medium'),
            'severity': None,
            'service_name': fields.get('customfield_service'),  # Custom field
            'affected_system': fields.get('customfield_affected_system'),  # Custom field
            'description': fields.get('summary'),
            'status': status_map.get(fields.get('status', {}).get('name'), 'new'),
            'created_time': fields.get('created'),
            'updated_time': fields.get('updated'),
            'assigned_group': fields.get('customfield_team'),  # Custom field
            'assigned_engineer': fields.get('assignee', {}).get('emailAddress'),
            'source_system': 'jira',
            'external_url': f"{self.api_url}/browse/{raw_ticket.get('key')}"
        }


def create_itsm_client(platform: str, api_url: str, api_token: str, auth_type: str = 'token') -> ITSMClient:
    """
    Factory function to create ITSM client based on platform
    
    Args:
        platform: ITSM platform name ('servicenow', 'jira', etc.)
        api_url: ITSM API base URL
        api_token: API authentication token
        auth_type: Authentication type ('token', 'basic', 'oauth')
    
    Returns:
        ITSMClient instance
    """
    clients = {
        'servicenow': ServiceNowClient,
        'jira': JiraClient
    }
    
    client_class = clients.get(platform.lower())
    if not client_class:
        raise ValueError(f"Unsupported ITSM platform: {platform}")
    
    return client_class(api_url, api_token, auth_type)
