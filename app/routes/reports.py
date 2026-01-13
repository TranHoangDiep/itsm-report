"""
Report API Routes
"""
from flask import request
from flask_restx import Namespace, Resource
from app.services.report_service import ReportService
from app.services.statistics_service import StatisticsService
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

api = Namespace('report', description='Report generation operations')

@api.route('/summary')
class SummaryReport(Resource):
    @api.doc('summary_report')
    def get(self):
        """Generate overall ticket summary report"""
        try:
            report, error = ReportService.generate_summary_report()
            
            if error:
                return {'error': error}, 500
            
            return report, 200
            
        except Exception as e:
            logger.error(f"Error generating summary report: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/sla')
class SLAReport(Resource):
    @api.doc('sla_report')
    def get(self):
        """Generate SLA compliance report"""
        try:
            report, error = ReportService.generate_sla_report()
            
            if error:
                return {'error': error}, 500
            
            return report, 200
            
        except Exception as e:
            logger.error(f"Error generating SLA report: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/by-service')
class ServiceReport(Resource):
    @api.doc('service_report')
    def get(self):
        """Generate ticket breakdown per service"""
        try:
            report, error = ReportService.generate_service_report()
            
            if error:
                return {'error': error}, 500
            
            return report, 200
            
        except Exception as e:
            logger.error(f"Error generating service report: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/top-systems')
class TopSystemsReport(Resource):
    @api.doc('top_systems_report')
    @api.param('limit', 'Number of top systems to return', type=int, default=10)
    def get(self):
        """Generate report of most affected systems"""
        try:
            limit = int(request.args.get('limit', 10))
            report, error = ReportService.generate_top_systems_report(limit)
            
            if error:
                return {'error': error}, 500
            
            return report, 200
            
        except Exception as e:
            logger.error(f"Error generating top systems report: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/customer-overview')
class CustomerOverview(Resource):
    @api.doc('customer_overview')
    @api.param('customer_code', 'Filter by specific customer code')
    @api.param('date_from', 'Start date (YYYY-MM-DD)')
    @api.param('date_to', 'End date (YYYY-MM-DD)')
    def get(self):
        """Get ticket statistics grouped by customer"""
        try:
            customer_code = request.args.get('customer_code')
            date_from = request.args.get('date_from')
            date_to = request.args.get('date_to')
            
            # Parse dates if provided
            if date_from:
                date_from = datetime.strptime(date_from, '%Y-%m-%d')
            if date_to:
                date_to = datetime.strptime(date_to, '%Y-%m-%d')
            
            stats, error = StatisticsService.get_customer_overview(
                customer_code=customer_code,
                date_from=date_from,
                date_to=date_to
            )
            
            if error:
                return {'error': error}, 500
            
            return {
                'customers': stats,
                'total_customers': len(stats)
            }, 200
            
        except ValueError as e:
            return {'error': f'Invalid date format. Use YYYY-MM-DD: {str(e)}'}, 400
        except Exception as e:
            logger.error(f"Error generating customer overview: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/engineer-overview')
class EngineerOverview(Resource):
    @api.doc('engineer_overview')
    @api.param('engineer_name', 'Filter by specific engineer name')
    @api.param('date_from', 'Start date (YYYY-MM-DD)')
    @api.param('date_to', 'End date (YYYY-MM-DD)')
    def get(self):
        """Get ticket statistics grouped by engineer"""
        try:
            engineer_name = request.args.get('engineer_name')
            date_from = request.args.get('date_from')
            date_to = request.args.get('date_to')
            
            # Parse dates if provided
            if date_from:
                date_from = datetime.strptime(date_from, '%Y-%m-%d')
            if date_to:
                date_to = datetime.strptime(date_to, '%Y-%m-%d')
            
            stats, error = StatisticsService.get_engineer_overview(
                engineer_name=engineer_name,
                date_from=date_from,
                date_to=date_to
            )
            
            if error:
                return {'error': error}, 500
            
            return {
                'engineers': stats,
                'total_engineers': len(stats)
            }, 200
            
        except ValueError as e:
            return {'error': f'Invalid date format. Use YYYY-MM-DD: {str(e)}'}, 400
        except Exception as e:
            logger.error(f"Error generating engineer overview: {str(e)}")
            return {'error': str(e)}, 500

@api.route('/system-overview')
class SystemOverview(Resource):
    @api.doc('system_overview')
    def get(self):
        """Get overall system statistics"""
        try:
            stats, error = StatisticsService.get_system_overview()
            
            if error:
                return {'error': error}, 500
            
            return stats, 200
            
        except Exception as e:
            logger.error(f"Error generating system overview: {str(e)}")
            return {'error': str(e)}, 500
