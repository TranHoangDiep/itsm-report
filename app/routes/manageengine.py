"""
ManageEngine API Routes
"""
from flask import request, jsonify
from flask_restx import Namespace, Resource
from app.services.manageengine_api_service import manageengine_api_service
import logging

logger = logging.getLogger(__name__)

api = Namespace('manageengine', description='ManageEngine direct database operations')


@api.route('/test-connection')
class TestConnection(Resource):
    @api.doc('test_manageengine_api_connection')
    def get(self):
        """Test ManageEngine API connection"""
        try:
            success, error = manageengine_api_service.test_connection()
            
            if success:
                return {
                    'status': 'success',
                    'message': 'Successfully connected to ManageEngine API'
                }, 200
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to connect: {error}'
                }, 500
                
        except Exception as e:
            logger.error(f"Connection test failed: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/requests')
class AllRequests(Resource):
    @api.doc('get_all_requests')
    @api.param('limit', 'Maximum number of records', type=int, default=100)
    @api.param('status', 'Filter by status (Open, Closed, etc.)')
    def get(self):
        """Get all service requests from ManageEngine API"""
        try:
            limit = int(request.args.get('limit', 100))
            status = request.args.get('status')
            
            results, error = manageengine_api_service.get_all_requests(
                limit=limit,
                status=status
            )
            
            if error:
                return {'error': error}, 500
            
            return {
                'total': len(results),
                'requests': results
            }, 200
            
        except Exception as e:
            logger.error(f"Error fetching requests: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/requests/by-technician')
class RequestsByTechnician(Resource):
    @api.doc('get_requests_by_technician')
    @api.param('technician_name', 'Filter by technician name')
    def get(self):
        """Get request statistics grouped by technician"""
        try:
            technician_name = request.args.get('technician_name')
            
            results, error = manageengine_api_service.get_requests_by_technician(
                technician_name=technician_name
            )
            
            if error:
                return {'error': error}, 500
            
            return {
                'total_technicians': len(results),
                'technicians': results
            }, 200
            
        except Exception as e:
            logger.error(f"Error fetching technician stats: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/requests/by-customer')
class RequestsByCustomer(Resource):
    @api.doc('get_requests_by_customer')
    @api.param('customer_name', 'Filter by customer name')
    def get(self):
        """Get request statistics grouped by customer"""
        try:
            customer_name = request.args.get('customer_name')
            
            results, error = manageengine_api_service.get_requests_by_customer(
                customer_name=customer_name
            )
            
            if error:
                return {'error': error}, 500
            
            return {
                'total_customers': len(results),
                'customers': results
            }, 200
            
        except Exception as e:
            logger.error(f"Error fetching customer stats: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/distribution/status')
class StatusDistribution(Resource):
    @api.doc('get_status_distribution')
    def get(self):
        """Get ticket distribution by status"""
        try:
            results, error = manageengine_api_service.get_status_distribution()
            
            if error:
                return {'error': error}, 500
            
            return {
                'distribution': results
            }, 200
            
        except Exception as e:
            logger.error(f"Error fetching status distribution: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/distribution/category')
class CategoryDistribution(Resource):
    @api.doc('get_category_distribution')
    def get(self):
        """Get ticket distribution by category (top 10)"""
        try:
            results, error = manageengine_api_service.get_category_distribution()
            
            if error:
                return {'error': error}, 500
            
            return {
                'distribution': results
            }, 200
            
        except Exception as e:
            logger.error(f"Error fetching category distribution: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/dashboard/summary')
class DashboardSummary(Resource):
    @api.doc('get_dashboard_summary')
    def get(self):
        """Get overall dashboard summary statistics"""
        try:
            results, error = manageengine_api_service.get_dashboard_summary()
            
            if error:
                return {'error': error}, 500
            
            return results, 200
            
        except Exception as e:
            logger.error(f"Error fetching dashboard summary: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/reports/periodic')
class PeriodicReports(Resource):
    def get(self):
        """Get periodic report statistics (Week, Month, Quarter, Year)"""
        try:
            stats, error = manageengine_api_service.get_periodic_statistics()
            if error:
                return {'error': error}, 500
            return stats
        except Exception as e:
            logger.error(f"Error fetching periodic stats: {str(e)}")
            return {'error': str(e)}, 500
