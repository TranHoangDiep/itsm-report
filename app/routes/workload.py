"""
Engineer Workload Report API Routes
"""
from flask import request, jsonify
from flask_restx import Namespace, Resource
from app.services.engineer_workload_service import get_engineer_workload_service
import logging

logger = logging.getLogger(__name__)

api = Namespace('workload', description='Engineer workload evaluation operations')


@api.route('/engineer/<string:engineer_name>')
class EngineerWorkloadReport(Resource):
    @api.doc('get_engineer_workload_report')
    @api.param('days', 'Number of days to analyze', type=int, default=30)
    def get(self, engineer_name):
        """
        Generate comprehensive workload evaluation report for an engineer
        
        Returns detailed analysis including:
        - Executive summary
        - Ticket volume & distribution
        - Time & effort metrics
        - Workload intensity
        - SLA & quality indicators
        - Comparative analysis vs team
        - Actionable recommendations
        """
        try:
            days = int(request.args.get('days', 30))
            
            workload_service = get_engineer_workload_service()
            report, error = workload_service.generate_workload_report(engineer_name, days)
            
            if error:
                return {'error': error}, 404 if 'not found' in error.lower() else 500
            
            return report, 200
            
        except Exception as e:
            logger.error(f"Error generating workload report: {str(e)}")
            return {'error': str(e)}, 500


@api.route('/team-summary')
class TeamWorkloadSummary(Resource):
    @api.doc('get_team_workload_summary')
    def get(self):
        """
        Get workload summary for all engineers in the team
        """
        try:
            from app.services.manageengine_api_service import manageengine_api_service
            
            team_stats, error = manageengine_api_service.get_requests_by_technician()
            
            if error:
                return {'error': error}, 500
            
            # Enhance with workload status
            import statistics
            
            if team_stats:
                avg_tickets = statistics.mean([s['total_tickets'] for s in team_stats])
                
                for engineer in team_stats:
                    variance = ((engineer['total_tickets'] - avg_tickets) / avg_tickets * 100) if avg_tickets > 0 else 0
                    
                    if variance > 30:
                        engineer['workload_status'] = 'Over-utilized'
                    elif variance < -30:
                        engineer['workload_status'] = 'Under-utilized'
                    else:
                        engineer['workload_status'] = 'Balanced'
                    
                    engineer['variance_from_avg'] = round(variance, 2)
            
            return {
                'total_engineers': len(team_stats),
                'team_stats': team_stats
            }, 200
            
        except Exception as e:
            logger.error(f"Error getting team summary: {str(e)}")
            return {'error': str(e)}, 500
