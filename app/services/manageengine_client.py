"""
ManageEngine ITSM Client Implementation
Supports ServiceDesk Plus API integration
"""
from app.services.itsm_client import ITSMClient
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class ManageEngineClient(ITSMClient):
    """ManageEngine ServiceDesk Plus ITSM client"""
    
    def __init__(self, api_url: str, api_token: str, auth_type: str = 'token'):
        """
        Initialize ManageEngine client
        
        Args:
            api_url: ManageEngine API base URL (e.g., http://sdp-server:8080)
            api_token: API key from ManageEngine
            auth_type: Authentication type (default: 'token')
        """
        super().__init__(api_url, api_token, auth_type)
        
        # ManageEngine specific headers
        self.session.headers.update({
            'TECHNICIAN_KEY': api_token,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def fetch_tickets(self, filters: Optional[Dict] = None) -> List[Dict]:
        """
        Fetch requests (tickets) from ManageEngine ServiceDesk Plus
        
        API Endpoint: /api/v3/requests
        Documentation: https://www.manageengine.com/products/service-desk/sdpod-v3-api/
        """
        try:
            # ManageEngine API v3 endpoint
            endpoint = f"{self.api_url}/api/v3/requests"
            
            # Build query parameters
            params = {
                'input_data': self._build_query_filter(filters)
            }
            
            logger.info(f"Fetching tickets from ManageEngine: {endpoint}")
            
            response = self.session.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # ManageEngine returns data in 'requests' key
            requests = data.get('requests', [])
            
            logger.info(f"Fetched {len(requests)} tickets from ManageEngine")
            return requests
            
        except Exception as e:
            logger.error(f"Error fetching ManageEngine tickets: {str(e)}")
            raise
    
    def _build_query_filter(self, filters: Optional[Dict] = None) -> str:
        """
        Build ManageEngine API query filter
        
        Example filter format:
        {
            "list_info": {
                "row_count": 100,
                "start_index": 1,
                "sort_field": "created_time",
                "sort_order": "desc"
            }
        }
        """
        import json
        
        query = {
            "list_info": {
                "row_count": filters.get('limit', 100) if filters else 100,
                "start_index": 1,
                "sort_field": "created_time",
                "sort_order": "desc"
            }
        }
        
        # Add search criteria if filters provided
        if filters:
            search_criteria = []
            
            if 'status' in filters:
                search_criteria.append({
                    "field": "status.name",
                    "condition": "is",
                    "value": filters['status']
                })
            
            if 'priority' in filters:
                search_criteria.append({
                    "field": "priority.name",
                    "condition": "is",
                    "value": filters['priority']
                })
            
            if 'created_after' in filters:
                search_criteria.append({
                    "field": "created_time",
                    "condition": "greater than",
                    "value": filters['created_after']
                })
            
            if search_criteria:
                query["search_criteria"] = search_criteria
        
        return json.dumps(query)
    
    def normalize_ticket(self, raw_ticket: Dict) -> Dict:
        """
        Normalize ManageEngine request to internal ticket schema
        
        ManageEngine Request Structure:
        {
            "subject": "Email service down",
            "request_id": 12345,
            "status": {"name": "Open", "id": 1},
            "priority": {"name": "High", "id": 2},
            "created_time": {"display_value": "Jan 12, 2026 10:00 AM", "value": "1736668800000"},
            "technician": {"email_id": "tech@company.com", "name": "John Doe"},
            "group": {"name": "IT Support"},
            "site": {"name": "Main Office"},
            "category": {"name": "Hardware"},
            "subcategory": {"name": "Server"},
            "item": {"name": "Email Server"}
        }
        """
        # Priority mapping
        priority_map = {
            'Low': 'low',
            'Medium': 'medium',
            'High': 'high',
            'Urgent': 'critical',
            'Critical': 'critical'
        }
        
        # Status mapping
        status_map = {
            'Open': 'new',
            'In Progress': 'in_progress',
            'On Hold': 'pending',
            'Pending': 'pending',
            'Resolved': 'resolved',
            'Closed': 'closed'
        }
        
        # Extract fields safely
        request_id = raw_ticket.get('id') or raw_ticket.get('request_id')
        status_obj = raw_ticket.get('status', {})
        priority_obj = raw_ticket.get('priority', {})
        technician_obj = raw_ticket.get('technician', {})
        group_obj = raw_ticket.get('group', {})
        created_time_obj = raw_ticket.get('created_time', {})
        
        # Determine ticket type based on category
        category = raw_ticket.get('category', {}).get('name', '').lower()
        if 'incident' in category:
            ticket_type = 'incident'
        elif 'change' in category:
            ticket_type = 'change'
        else:
            ticket_type = 'request'
        
        # Build affected system from category/subcategory/item
        affected_parts = []
        if raw_ticket.get('category'):
            affected_parts.append(raw_ticket['category'].get('name', ''))
        if raw_ticket.get('subcategory'):
            affected_parts.append(raw_ticket['subcategory'].get('name', ''))
        if raw_ticket.get('item'):
            affected_parts.append(raw_ticket['item'].get('name', ''))
        affected_system = ' - '.join(filter(None, affected_parts)) or None
        
        # Convert timestamp (ManageEngine uses milliseconds)
        created_time = None
        if created_time_obj.get('value'):
            from datetime import datetime
            timestamp_ms = int(created_time_obj['value'])
            created_time = datetime.fromtimestamp(timestamp_ms / 1000).isoformat()
        
        return {
            'ticket_id': f"REQ{request_id}",
            'ticket_type': ticket_type,
            'priority': priority_map.get(priority_obj.get('name'), 'medium'),
            'severity': None,  # ManageEngine doesn't have severity by default
            'service_name': raw_ticket.get('service', {}).get('name'),
            'affected_system': affected_system,
            'hostname': raw_ticket.get('site', {}).get('name'),  # Use site as hostname
            'description': raw_ticket.get('subject'),
            'status': status_map.get(status_obj.get('name'), 'new'),
            'created_time': created_time,
            'updated_time': None,  # Add if available in response
            'assigned_group': group_obj.get('name'),
            'assigned_engineer': technician_obj.get('email_id') or technician_obj.get('name'),
            'source_system': 'manageengine',
            'external_url': f"{self.api_url}/WorkOrder.do?woMode=viewWO&woID={request_id}"
        }
    
    def get_ticket_details(self, ticket_id: str) -> Dict:
        """
        Get detailed information for a specific ticket
        
        Args:
            ticket_id: ManageEngine request ID
        
        Returns:
            Detailed ticket information
        """
        try:
            endpoint = f"{self.api_url}/api/v3/requests/{ticket_id}"
            
            response = self.session.get(endpoint, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data.get('request', {})
            
        except Exception as e:
            logger.error(f"Error fetching ticket {ticket_id}: {str(e)}")
            raise


# Update the factory function to include ManageEngine
def create_itsm_client_extended(platform: str, api_url: str, api_token: str, auth_type: str = 'token'):
    """
    Extended factory function with ManageEngine support
    
    Args:
        platform: ITSM platform name ('servicenow', 'jira', 'manageengine')
        api_url: ITSM API base URL
        api_token: API authentication token
        auth_type: Authentication type ('token', 'basic', 'oauth')
    
    Returns:
        ITSMClient instance
    """
    from app.services.itsm_client import ServiceNowClient, JiraClient
    
    clients = {
        'servicenow': ServiceNowClient,
        'jira': JiraClient,
        'manageengine': ManageEngineClient
    }
    
    client_class = clients.get(platform.lower())
    if not client_class:
        raise ValueError(f"Unsupported ITSM platform: {platform}. Supported: {list(clients.keys())}")
    
    return client_class(api_url, api_token, auth_type)
