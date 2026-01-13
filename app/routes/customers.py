"""
Customer API Routes
"""
from flask import request
from flask_restx import Namespace, Resource, fields
from app.services.customer_service import CustomerService
import logging

logger = logging.getLogger(__name__)

api = Namespace('customers', description='Customer/Tenant management operations')

# Define request/response models for Swagger documentation
customer_model = api.model('Customer', {
    'customer_code': fields.String(required=True, description='Unique customer code (e.g., ACME, CUST001)'),
    'customer_name': fields.String(required=True, description='Customer name'),
    'contact_email': fields.String(description='Contact email'),
    'contact_phone': fields.String(description='Contact phone'),
    'is_active': fields.Boolean(description='Active status', default=True),
    'notes': fields.String(description='Additional notes')
})

customer_response_model = api.model('CustomerResponse', {
    'id': fields.Integer(description='Customer ID'),
    'customer_code': fields.String(description='Customer code'),
    'customer_name': fields.String(description='Customer name'),
    'contact_email': fields.String(description='Contact email'),
    'contact_phone': fields.String(description='Contact phone'),
    'is_active': fields.Boolean(description='Active status'),
    'created_at': fields.String(description='Creation timestamp'),
    'updated_at': fields.String(description='Last update timestamp'),
    'notes': fields.String(description='Additional notes'),
    'ticket_count': fields.Integer(description='Number of tickets')
})

customer_stats_model = api.model('CustomerStats', {
    'customer_code': fields.String(description='Customer code'),
    'customer_name': fields.String(description='Customer name'),
    'total_tickets': fields.Integer(description='Total tickets'),
    'open_tickets': fields.Integer(description='Open tickets'),
    'closed_tickets': fields.Integer(description='Closed tickets'),
    'within_sla': fields.Integer(description='Tickets within SLA'),
    'breached_sla': fields.Integer(description='Tickets with breached SLA'),
    'sla_compliance': fields.Float(description='SLA compliance percentage')
})

@api.route('/')
class CustomerList(Resource):
    @api.doc('list_customers')
    @api.param('include_inactive', 'Include inactive customers', type=bool, default=False)
    def get(self):
        """List all customers"""
        try:
            include_inactive = request.args.get('include_inactive', 'false').lower() == 'true'
            
            customers, error = CustomerService.list_customers(include_inactive=include_inactive)
            
            if error:
                return {'error': error}, 400
            
            return [customer.to_dict() for customer in customers], 200
            
        except Exception as e:
            logger.error(f"Error listing customers: {str(e)}")
            return {'error': str(e)}, 500
    
    @api.doc('create_customer')
    @api.expect(customer_model)
    def post(self):
        """Create a new customer"""
        try:
            data = request.json
            
            customer, error = CustomerService.create_customer(data)
            
            if error:
                return {'error': error}, 400
            
            return customer.to_dict(), 201
            
        except Exception as e:
            logger.error(f"Error creating customer: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/<string:customer_code>')
@api.param('customer_code', 'The customer code')
class CustomerResource(Resource):
    @api.doc('get_customer')
    def get(self, customer_code):
        """Get a specific customer"""
        try:
            customer, error = CustomerService.get_customer(customer_code)
            
            if error:
                return {'error': error}, 404
            
            return customer.to_dict(), 200
            
        except Exception as e:
            logger.error(f"Error getting customer {customer_code}: {str(e)}")
            return {'error': str(e)}, 500
    
    @api.doc('update_customer')
    @api.expect(customer_model)
    def put(self, customer_code):
        """Update a customer"""
        try:
            data = request.json
            
            customer, error = CustomerService.update_customer(customer_code, data)
            
            if error:
                return {'error': error}, 400
            
            return customer.to_dict(), 200
            
        except Exception as e:
            logger.error(f"Error updating customer {customer_code}: {str(e)}")
            return {'error': str(e)}, 500
    
    @api.doc('delete_customer')
    def delete(self, customer_code):
        """Deactivate a customer (soft delete)"""
        try:
            success, error = CustomerService.delete_customer(customer_code)
            
            if error:
                return {'error': error}, 400
            
            return {'message': f'Customer {customer_code} deactivated successfully'}, 200
            
        except Exception as e:
            logger.error(f"Error deleting customer {customer_code}: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/<string:customer_code>/stats')
@api.param('customer_code', 'The customer code')
class CustomerStats(Resource):
    @api.doc('get_customer_stats')
    def get(self, customer_code):
        """Get customer statistics"""
        try:
            stats, error = CustomerService.get_customer_stats(customer_code)
            
            if error:
                return {'error': error}, 404
            
            return stats, 200
            
        except Exception as e:
            logger.error(f"Error getting customer stats for {customer_code}: {str(e)}")
            return {'error': str(e)}, 500
