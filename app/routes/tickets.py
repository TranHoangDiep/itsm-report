"""
Ticket API Routes
"""
from flask import request
from flask_restx import Namespace, Resource, fields
from app.services.ticket_service import TicketService
from app.models.ticket import TicketType, Priority, Severity, Status
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

api = Namespace('tickets', description='Ticket management operations')

# Define request/response models for Swagger documentation
ticket_model = api.model('Ticket', {
    'customer_code': fields.String(description='Customer code (for multi-tenant)'),
    'ticket_id': fields.String(required=True, description='Unique ticket identifier'),
    'ticket_type': fields.String(required=True, enum=['incident', 'request', 'change']),
    'priority': fields.String(required=True, enum=['low', 'medium', 'high', 'critical']),
    'severity': fields.String(enum=['sev1', 'sev2', 'sev3', 'sev4']),
    'service_name': fields.String(description='Service name'),
    'affected_system': fields.String(description='Affected system'),
    'hostname': fields.String(description='Hostname'),
    'description': fields.String(description='Ticket description'),
    'status': fields.String(required=True, enum=['new', 'in_progress', 'pending', 'resolved', 'closed']),
    'assigned_group': fields.String(description='Assigned group'),
    'assigned_engineer': fields.String(description='Assigned engineer'),
})

@api.route('/')
class TicketList(Resource):
    @api.doc('list_tickets')
    @api.param('customer_code', 'Filter by customer code')
    @api.param('status', 'Filter by status')
    @api.param('priority', 'Filter by priority')
    @api.param('service_name', 'Filter by service')
    @api.param('page', 'Page number', type=int, default=1)
    @api.param('per_page', 'Items per page', type=int, default=50)
    def get(self):
        """List tickets with optional filters"""
        try:
            # Get query parameters
            filters = {}
            if request.args.get('customer_code'):
                filters['customer_code'] = request.args.get('customer_code')
            if request.args.get('status'):
                filters['status'] = Status(request.args.get('status'))
            if request.args.get('priority'):
                filters['priority'] = Priority(request.args.get('priority'))
            if request.args.get('service_name'):
                filters['service_name'] = request.args.get('service_name')
            if request.args.get('assigned_group'):
                filters['assigned_group'] = request.args.get('assigned_group')
            if request.args.get('assigned_engineer'):
                filters['assigned_engineer'] = request.args.get('assigned_engineer')
            
            page = int(request.args.get('page', 1))
            per_page = int(request.args.get('per_page', 50))
            
            # Query tickets
            result, error = TicketService.query_tickets(filters, page, per_page)
            
            if error:
                return {'error': error}, 400
            
            return {
                'tickets': [ticket.to_dict() for ticket in result['tickets']],
                'pagination': {
                    'total': result['total'],
                    'page': result['page'],
                    'per_page': result['per_page'],
                    'pages': result['pages']
                }
            }, 200
            
        except Exception as e:
            logger.error(f"Error listing tickets: {str(e)}")
            return {'error': str(e)}, 500
    
    @api.doc('create_ticket')
    @api.expect(ticket_model)
    def post(self):
        """Create a new ticket"""
        try:
            data = request.json
            
            # Validate required fields
            required_fields = ['ticket_id', 'ticket_type', 'priority', 'status']
            for field in required_fields:
                if field not in data:
                    return {'error': f'Missing required field: {field}'}, 400
            
            # Convert enum strings to enum types
            data['ticket_type'] = TicketType(data['ticket_type'])
            data['priority'] = Priority(data['priority'])
            data['status'] = Status(data['status'])
            if 'severity' in data and data['severity']:
                data['severity'] = Severity(data['severity'])
            
            # Parse datetime fields if provided
            if 'created_time' in data:
                data['created_time'] = datetime.fromisoformat(data['created_time'])
            if 'updated_time' in data:
                data['updated_time'] = datetime.fromisoformat(data['updated_time'])
            
            # Create ticket
            ticket, error = TicketService.create_ticket(data)
            
            if error:
                return {'error': error}, 400
            
            return ticket.to_dict(), 201
            
        except ValueError as e:
            return {'error': f'Invalid enum value: {str(e)}'}, 400
        except Exception as e:
            logger.error(f"Error creating ticket: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/<string:ticket_id>')
@api.param('ticket_id', 'The ticket identifier')
class TicketResource(Resource):
    @api.doc('get_ticket')
    def get(self, ticket_id):
        """Get a specific ticket"""
        try:
            ticket, error = TicketService.get_ticket(ticket_id)
            
            if error:
                return {'error': error}, 404
            
            return ticket.to_dict(), 200
            
        except Exception as e:
            logger.error(f"Error getting ticket {ticket_id}: {str(e)}")
            return {'error': str(e)}, 500
    
    @api.doc('update_ticket')
    @api.expect(ticket_model)
    def put(self, ticket_id):
        """Update a ticket"""
        try:
            data = request.json
            
            # Convert enum strings to enum types if present
            if 'ticket_type' in data:
                data['ticket_type'] = TicketType(data['ticket_type'])
            if 'priority' in data:
                data['priority'] = Priority(data['priority'])
            if 'status' in data:
                data['status'] = Status(data['status'])
            if 'severity' in data and data['severity']:
                data['severity'] = Severity(data['severity'])
            
            # Update ticket
            ticket, error = TicketService.update_ticket(ticket_id, data)
            
            if error:
                return {'error': error}, 400
            
            return ticket.to_dict(), 200
            
        except ValueError as e:
            return {'error': f'Invalid enum value: {str(e)}'}, 400
        except Exception as e:
            logger.error(f"Error updating ticket {ticket_id}: {str(e)}")
            return {'error': str(e)}, 500
