"""
Customer Report API Routes
"""
from flask import request
from flask_restx import Namespace, Resource
from app.services.customer_report_service import get_customer_report_service
import logging

logger = logging.getLogger(__name__)

api = Namespace('customer-reports', description='Professional customer service reports')

@api.route('/<string:customer_name>')
class CustomerServiceReport(Resource):
    @api.doc('get_customer_service_report')
    @api.param('days', 'Reporting period in days', type=int, default=30)
    def get(self, customer_name):
        """
        Generate a professional service report for a customer
        """
        try:
            days = int(request.args.get('days', 30))
            service = get_customer_report_service()
            report, error = service.generate_customer_report(customer_name, days)
            
            if error:
                return {'error': error}, 404 if 'not found' in error.lower() else 500
                
            return report, 200
            
        except Exception as e:
            logger.error(f"Error generating customer report: {str(e)}")
            return {'error': str(e)}, 500
