"""
Customer Detail View - Xem chi tiết tickets của 1 khách hàng
"""
from flask import request, jsonify
from flask_restx import Namespace, Resource
from app.services.manageengine_api_service import manageengine_api_service
import logging

logger = logging.getLogger(__name__)

api = Namespace('customer-detail', description='Customer detail operations')


@api.route('/<string:customer_name>')
class CustomerDetail(Resource):
    @api.doc('get_customer_detail')
    def get(self, customer_name):
        """
        Get detailed view for a specific customer
        Shows:
        - Customer tickets with status
        - Technicians handling those tickets
        - Technician workload
        """
        try:
            # Get all requests for this customer
            all_requests, error = manageengine_api_service.get_all_requests(limit=1000)
            
            if error:
                return {'error': error}, 500
            
            # Filter by customer
            customer_tickets = [
                req for req in all_requests 
                if req.get('customer_name', '').lower() == customer_name.lower()
            ]
            
            if not customer_tickets:
                return {
                    'customer_name': customer_name,
                    'message': 'No tickets found for this customer',
                    'total_tickets': 0
                }, 404
            
            # Group tickets by status
            status_breakdown = {}
            technician_workload = {}
            
            for ticket in customer_tickets:
                # Status breakdown
                status = ticket.get('status', 'Unknown')
                if status not in status_breakdown:
                    status_breakdown[status] = {
                        'count': 0,
                        'tickets': []
                    }
                status_breakdown[status]['count'] += 1
                status_breakdown[status]['tickets'].append({
                    'id': ticket.get('request_id'),
                    'subject': ticket.get('subject'),
                    'technician': ticket.get('technician'),
                    'priority': ticket.get('priority'),
                    'created_time': ticket.get('created_time'),
                    'is_overdue': ticket.get('is_overdue')
                })
                
                # Technician workload for this customer
                tech_name = ticket.get('technician') or 'Unassigned'
                if tech_name not in technician_workload:
                    technician_workload[tech_name] = {
                        'technician_name': tech_name,
                        'tickets_for_this_customer': 0,
                        'ticket_ids': []
                    }
                technician_workload[tech_name]['tickets_for_this_customer'] += 1
                technician_workload[tech_name]['ticket_ids'].append(ticket.get('request_id'))
            
            # Get total workload for each technician (across all customers)
            all_tech_stats, _ = manageengine_api_service.get_requests_by_technician()
            
            # Merge total workload info
            for tech_name, workload in technician_workload.items():
                tech_total = next(
                    (t for t in all_tech_stats if t['technician_name'] == tech_name),
                    None
                )
                if tech_total:
                    workload['total_tickets_all_customers'] = tech_total['total_tickets']
                    workload['open_tickets'] = tech_total['open_tickets']
                    workload['closed_tickets'] = tech_total['closed_tickets']
                    workload['overdue_tickets'] = tech_total['overdue_tickets']
                else:
                    workload['total_tickets_all_customers'] = workload['tickets_for_this_customer']
            
            return {
                'customer_name': customer_name,
                'total_tickets': len(customer_tickets),
                'status_breakdown': status_breakdown,
                'technicians': list(technician_workload.values()),
                'tickets': customer_tickets
            }, 200
            
        except Exception as e:
            logger.error(f"Error getting customer detail: {str(e)}")
            return {'error': str(e)}, 500
