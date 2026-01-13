"""
ManageEngine API Service
Call ManageEngine API to get ticket data instead of direct database queries
"""
import requests
import logging
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import os
import json
from flask import current_app

logger = logging.getLogger(__name__)


class ManageEngineAPIService:
    """Service for calling ManageEngine ServiceDesk Plus API"""
    
    def __init__(self):
        self.base_url = os.getenv('ME_API_URL', 'https://itsm.cmcts.com.vn')
        self.api_key = os.getenv('ME_API_KEY', '')
        self.headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'authtoken': self.api_key
        }
    
    def _call_api(self, endpoint: str, params: dict = None) -> Tuple[Optional[dict], Optional[str]]:
        """
        Call ManageEngine API
        
        Args:
            endpoint: API endpoint (e.g., '/api/v3/requests')
            params: Query parameters
            
        Returns:
            Tuple of (response data, error message)
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.get(
                url,
                headers=self.headers,
                params=params,
                verify=False,  # For development only
                timeout=30
            )
            
            response.raise_for_status()
            return response.json(), None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API call failed: {str(e)}")
            return None, str(e)
    
    def get_all_requests(self, limit: int = 100, status: str = None) -> Tuple[List[Dict], Optional[str]]:
        """
        Get all service requests
        
        Args:
            limit: Maximum number of records
            status: Filter by status name (optional)
            
        Returns:
            Tuple of (requests list, error message)
        """
        # ManageEngine V3 API requires input_data for pagination and higher row counts
        list_info = {
            "list_info": {
                "row_count": limit,
                "start_index": 1,
                "sort_field": "created_time",
                "sort_order": "desc"
            }
        }
        
        if status:
            list_info["list_info"]["search_fields"] = {"status.name": status}
            
        params = {'input_data': json.dumps(list_info)}
        
        data, error = self._call_api('/api/v3/requests', params)
        
        if error:
            return [], error
        
        requests_list = data.get('requests', []) if data else []
        
        # Limit results client-side
        requests_list = requests_list[:limit]
        
        # Filter by Managed Customers if configured
        managed_customers = current_app.config.get('MANAGED_CUSTOMERS', [])
        if managed_customers:
            requests_list = [
                req for req in requests_list
                if req and req.get('account', {}).get('name') in managed_customers
            ]
        
        # Filter by status if provided
        if status:
            requests_list = [
                req for req in requests_list 
                if req and req.get('status', {}).get('name', '').lower() == status.lower()
            ]
        
        # Transform to simplified format
        result = []
        for req in requests_list:
            if not req:  # Skip None values
                continue
                
            result.append({
                'request_id': req.get('id'),
                'subject': req.get('subject'),
                'requester': req.get('requester', {}).get('name') if req.get('requester') else None,
                'status': req.get('status', {}).get('name') if req.get('status') else None,
                'status_color': req.get('status', {}).get('color') if req.get('status') else None,
                'priority': req.get('priority', {}).get('name') if req.get('priority') else None,
                'priority_color': req.get('priority', {}).get('color') if req.get('priority') else None,
                'category': req.get('category', {}).get('name') if req.get('category') else None,
                'technician': req.get('technician', {}).get('name') if req.get('technician') else None,
                'technician_email': req.get('technician', {}).get('email_id') if req.get('technician') else None,
                'technician_status': req.get('technician', {}).get('status') if req.get('technician') else None,
                'customer_name': req.get('account', {}).get('name') if req.get('account') else None,
                'created_time': req.get('created_time', {}).get('display_value') if req.get('created_time') else None,
                'created_time_ms': req.get('created_time', {}).get('value') if req.get('created_time') else None,
                'due_by_time': req.get('due_by_time', {}).get('display_value') if req.get('due_by_time') else None,
                'is_overdue': req.get('is_overdue', False),
            })
        
        return result, None
    
    def get_request_detail(self, request_id: int) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Get detailed information for a specific request
        
        Args:
            request_id: Request ID
            
        Returns:
            Tuple of (request detail, error message)
        """
        data, error = self._call_api(f'/api/v3/requests/{request_id}')
        
        if error:
            return None, error
        
        req = data.get('request', {})
        
        return {
            'request_id': req.get('id'),
            'subject': req.get('subject'),
            'description': req.get('description'),
            'requester': req.get('requester', {}).get('name'),
            'status': req.get('status', {}).get('name'),
            'priority': req.get('priority', {}).get('name'),
            'category': req.get('category', {}).get('name') if req.get('category') else None,
            'technician': req.get('technician', {}).get('name'),
            'customer_name': req.get('account', {}).get('name'),
            'created_time': req.get('created_time', {}).get('display_value'),
            'due_by_time': req.get('due_by_time', {}).get('display_value'),
            'is_overdue': req.get('is_overdue', False),
            'has_attachments': req.get('has_attachments', False),
        }, None
    
    def get_requests_by_technician(self, technician_name: str = None) -> Tuple[List[Dict], Optional[str]]:
        """
        Get request statistics grouped by technician
        
        Args:
            technician_name: Filter by technician name (optional)
            
        Returns:
            Tuple of (statistics list, error message)
        """
        # Get all requests
        requests_list, error = self.get_all_requests(limit=1000)
        
        if error:
            return [], error
        
        # Group by technician
        tech_stats = {}
        
        for req in requests_list:
            tech_name = req.get('technician') or 'Unassigned'
            
            # Filter by technician name if provided
            if technician_name and technician_name.lower() not in tech_name.lower():
                continue
            
            if tech_name not in tech_stats:
                tech_stats[tech_name] = {
                    'technician_name': tech_name,
                    'total_tickets': 0,
                    'open_tickets': 0,
                    'closed_tickets': 0,
                    'in_progress_tickets': 0,
                    'overdue_tickets': 0,
                    'total_hours': 0,
                    'ticket_details': []
                }
            
            tech_stats[tech_name]['total_tickets'] += 1
            
            status = req.get('status', '').lower()
            if 'open' in status or 'new' in status:
                tech_stats[tech_name]['open_tickets'] += 1
            elif 'closed' in status or 'resolved' in status:
                tech_stats[tech_name]['closed_tickets'] += 1
            elif 'progress' in status or 'pending' in status:
                tech_stats[tech_name]['in_progress_tickets'] += 1
            
            if req.get('is_overdue'):
                tech_stats[tech_name]['overdue_tickets'] += 1
            
            # Calculate time spent (created to now for open, created to last_updated for closed)
            # This is an approximation since API doesn't provide exact time_spent
            created_ms = req.get('created_time_ms')
            if created_ms:
                try:
                    from datetime import datetime
                    created_time = datetime.fromtimestamp(int(created_ms) / 1000)
                    current_time = datetime.now()
                    time_diff = current_time - created_time
                    hours_spent = round(time_diff.total_seconds() / 3600, 2)
                    
                    tech_stats[tech_name]['total_hours'] += hours_spent
                    tech_stats[tech_name]['ticket_details'].append({
                        'ticket_id': req.get('request_id'),
                        'subject': req.get('subject'),
                        'hours_spent': hours_spent
                    })
                except:
                    pass
        
        # Remove ticket_details from final result (too verbose)
        result = []
        for tech_name, stats in tech_stats.items():
            stats_copy = stats.copy()
            stats_copy.pop('ticket_details', None)
            stats_copy['total_hours'] = round(stats_copy['total_hours'], 2)
            result.append(stats_copy)
        
        result = sorted(result, key=lambda x: x['total_tickets'], reverse=True)
        
        return result, None
    
    def get_requests_by_customer(self, customer_name: str = None) -> Tuple[List[Dict], Optional[str]]:
        """
        Get request statistics grouped by customer
        
        Args:
            customer_name: Filter by customer name (optional)
            
        Returns:
            Tuple of (statistics list, error message)
        """
        # Get all requests
        requests_list, error = self.get_all_requests(limit=1000)
        
        if error:
            return [], error
        
        # Group by customer
        customer_stats = {}
        
        for req in requests_list:
            cust_name = req.get('customer_name') or 'Unknown'
            
            # Filter by customer name if provided
            if customer_name and customer_name.lower() not in cust_name.lower():
                continue
            
            if cust_name not in customer_stats:
                customer_stats[cust_name] = {
                    'customer_name': cust_name,
                    'total_tickets': 0,
                    'open_tickets': 0,
                    'closed_tickets': 0,
                    'high_priority': 0,
                    'critical_priority': 0,
                    'total_hours': 0
                }
            
            customer_stats[cust_name]['total_tickets'] += 1
            
            status = req.get('status', '').lower()
            if 'open' in status or 'new' in status:
                customer_stats[cust_name]['open_tickets'] += 1
            elif 'closed' in status or 'resolved' in status:
                customer_stats[cust_name]['closed_tickets'] += 1
            
            priority = req.get('priority', '').lower()
            if 'high' in priority:
                customer_stats[cust_name]['high_priority'] += 1
            elif 'critical' in priority or 'urgent' in priority:
                customer_stats[cust_name]['critical_priority'] += 1
            
            # Calculate time spent
            created_ms = req.get('created_time_ms')
            if created_ms:
                try:
                    from datetime import datetime
                    created_time = datetime.fromtimestamp(int(created_ms) / 1000)
                    current_time = datetime.now()
                    time_diff = current_time - created_time
                    hours_spent = round(time_diff.total_seconds() / 3600, 2)
                    customer_stats[cust_name]['total_hours'] += hours_spent
                except:
                    pass
        
        # Round total hours
        result = []
        for cust_name, stats in customer_stats.items():
            stats['total_hours'] = round(stats['total_hours'], 2)
            result.append(stats)
        
        result = sorted(result, key=lambda x: x['total_tickets'], reverse=True)
        
        return result, None
    
    def get_priority_distribution(self) -> Tuple[List[Dict], Optional[str]]:
        """
        Get ticket distribution by priority
        
        Returns:
            Tuple of (distribution list, error message)
        """
        requests_list, error = self.get_all_requests(limit=1000)
        
        if error:
            return [], error
        
        priority_counts = {}
        total = len(requests_list)
        
        for req in requests_list:
            priority = req.get('priority') or 'Unknown'
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        result = [
            {
                'priority': priority,
                'count': count,
                'percentage': round((count / total * 100), 2) if total > 0 else 0
            }
            for priority, count in priority_counts.items()
        ]
        
        result.sort(key=lambda x: x['count'], reverse=True)
        
        return result, None
    
    def get_status_distribution(self) -> Tuple[List[Dict], Optional[str]]:
        """
        Get ticket distribution by status
        
        Returns:
            Tuple of (distribution list, error message)
        """
        requests_list, error = self.get_all_requests(limit=1000)
        
        if error:
            return [], error
        
        status_counts = {}
        total = len(requests_list)
        
        for req in requests_list:
            status = req.get('status') or 'Unknown'
            status_counts[status] = status_counts.get(status, 0) + 1
        
        result = [
            {
                'status': status,
                'count': count,
                'percentage': round((count / total * 100), 2) if total > 0 else 0
            }
            for status, count in status_counts.items()
        ]
        
        result.sort(key=lambda x: x['count'], reverse=True)
        
        return result, None
    
    def get_category_distribution(self) -> Tuple[List[Dict], Optional[str]]:
        """
        Get ticket distribution by category (top 10)
        
        Returns:
            Tuple of (distribution list, error message)
        """
        requests_list, error = self.get_all_requests(limit=1000)
        
        if error:
            return [], error
        
        category_counts = {}
        
        for req in requests_list:
            category = req.get('category') or 'Uncategorized'
            category_counts[category] = category_counts.get(category, 0) + 1
        
        result = [
            {
                'category': category,
                'count': count
            }
            for category, count in category_counts.items()
        ]
        
        result.sort(key=lambda x: x['count'], reverse=True)
        
        return result[:10], None
    
    def get_dashboard_summary(self) -> Tuple[Dict, Optional[str]]:
        """
        Get overall dashboard summary statistics
        
        Returns:
            Tuple of (summary dict, error message)
        """
        requests_list, error = self.get_all_requests(limit=1000)
        
        if error:
            return {}, error
        
        if not requests_list:
            return {
                'total_tickets': 0,
                'open_tickets': 0,
                'closed_tickets': 0,
                'in_progress_tickets': 0,
                'overdue_tickets': 0,
                'total_technicians': 0,
                'total_customers': 0
            }, None
        
        total_tickets = len(requests_list)
        open_tickets = 0
        closed_tickets = 0
        in_progress_tickets = 0
        overdue_tickets = 0
        
        technicians = set()
        customers = set()
        
        for req in requests_list:
            if not req:  # Skip None values
                continue
                
            status = req.get('status', '').lower() if req.get('status') else ''
            
            if 'open' in status or 'new' in status:
                open_tickets += 1
            elif 'closed' in status or 'resolved' in status:
                closed_tickets += 1
            elif 'progress' in status or 'pending' in status:
                in_progress_tickets += 1
            
            if req.get('is_overdue'):
                overdue_tickets += 1
            
            if req.get('technician'):
                technicians.add(req.get('technician'))
            
            if req.get('customer_name'):
                customers.add(req.get('customer_name'))
        
        return {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'closed_tickets': closed_tickets,
            'in_progress_tickets': in_progress_tickets,
            'overdue_tickets': overdue_tickets,
            'total_technicians': len(technicians),
            'total_customers': len(customers)
        }, None
    
    def get_periodic_statistics(self) -> Tuple[Dict, Optional[str]]:
        """
        Get ticket statistics grouped by Week, Month, Quarter, and Year
        """
        requests_list, error = self.get_all_requests(limit=1000)
        if error:
            return {}, error

        now = datetime.now()
        stats = {
            'weekly': {'total': 0, 'closed': 0, 'open': 0},
            'monthly': {'total': 0, 'closed': 0, 'open': 0},
            'quarterly': {'total': 0, 'closed': 0, 'open': 0},
            'yearly': {'total': 0, 'closed': 0, 'open': 0}
        }

        for req in requests_list:
            created_ms = req.get('created_time_ms')
            if not created_ms: continue
            
            created_at = datetime.fromtimestamp(int(created_ms) / 1000)
            status = req.get('status', '').lower()
            is_closed = 'closed' in status or 'resolved' in status
            
            # Year check
            if created_at.year == now.year:
                stats['yearly']['total'] += 1
                if is_closed: stats['yearly']['closed'] += 1
                else: stats['yearly']['open'] += 1
                
                # Quarter check
                if (created_at.month - 1) // 3 == (now.month - 1) // 3:
                    stats['quarterly']['total'] += 1
                    if is_closed: stats['quarterly']['closed'] += 1
                    else: stats['quarterly']['open'] += 1
                
                # Month check
                if created_at.month == now.month:
                    stats['monthly']['total'] += 1
                    if is_closed: stats['monthly']['closed'] += 1
                    else: stats['monthly']['open'] += 1
                    
                # Week check (last 7 days)
                if (now - created_at).days <= 7:
                    stats['weekly']['total'] += 1
                    if is_closed: stats['weekly']['closed'] += 1
                    else: stats['weekly']['open'] += 1
                    
        return stats, None


    def test_connection(self) -> Tuple[bool, Optional[str]]:
        """
        Test API connection
        
        Returns:
            Tuple of (success boolean, error message)
        """
        data, error = self._call_api('/api/v3/requests', {})
        
        if error:
            return False, error
        
        return True, None


# Singleton instance
manageengine_api_service = ManageEngineAPIService()
