"""
Report Service - Business logic for report generation
"""
from app.services.ticket_service import TicketService
from app.models.ticket import Ticket
from app import db
from sqlalchemy import func
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class ReportService:
    """Service class for report generation"""
    
    @staticmethod
    def generate_summary_report(filters=None):
        """Generate overall ticket summary report"""
        try:
            # Get ticket counts by status
            status_counts, error = TicketService.get_ticket_counts_by_status()
            if error:
                return None, error
            
            # Get ticket counts by priority
            priority_counts, error = TicketService.get_ticket_counts_by_priority()
            if error:
                return None, error
            
            # Get SLA compliance
            sla_data, error = TicketService.get_sla_compliance_rate()
            if error:
                return None, error
            
            # Get total tickets
            total_tickets = Ticket.query.count()
            
            # Get open tickets (new, in_progress, pending)
            open_tickets = Ticket.query.filter(
                Ticket.status.in_(['new', 'in_progress', 'pending'])
            ).count()
            
            report = {
                'generated_at': datetime.utcnow().isoformat(),
                'total_tickets': total_tickets,
                'open_tickets': open_tickets,
                'closed_tickets': total_tickets - open_tickets,
                'by_status': status_counts,
                'by_priority': priority_counts,
                'sla_compliance': sla_data
            }
            
            return report, None
            
        except Exception as e:
            logger.error(f"Error generating summary report: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def generate_sla_report(filters=None):
        """Generate SLA compliance report"""
        try:
            # Overall SLA compliance
            sla_data, error = TicketService.get_sla_compliance_rate()
            if error:
                return None, error
            
            # SLA by priority
            sla_by_priority = db.session.query(
                Ticket.priority,
                Ticket.sla_state,
                func.count(Ticket.id)
            ).group_by(Ticket.priority, Ticket.sla_state).all()
            
            priority_sla = {}
            for priority, sla_state, count in sla_by_priority:
                if priority.value not in priority_sla:
                    priority_sla[priority.value] = {}
                priority_sla[priority.value][sla_state.value] = count
            
            # SLA by service
            sla_by_service = db.session.query(
                Ticket.service_name,
                Ticket.sla_state,
                func.count(Ticket.id)
            ).filter(Ticket.service_name.isnot(None))\
             .group_by(Ticket.service_name, Ticket.sla_state).all()
            
            service_sla = {}
            for service, sla_state, count in sla_by_service:
                if service not in service_sla:
                    service_sla[service] = {}
                service_sla[service][sla_state.value] = count
            
            report = {
                'generated_at': datetime.utcnow().isoformat(),
                'overall_compliance': sla_data,
                'by_priority': priority_sla,
                'by_service': service_sla
            }
            
            return report, None
            
        except Exception as e:
            logger.error(f"Error generating SLA report: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def generate_service_report(filters=None):
        """Generate ticket breakdown per service"""
        try:
            # Tickets by service
            service_counts = db.session.query(
                Ticket.service_name,
                func.count(Ticket.id)
            ).filter(Ticket.service_name.isnot(None))\
             .group_by(Ticket.service_name).all()
            
            services = []
            for service_name, count in service_counts:
                # Get status breakdown for this service
                status_breakdown = db.session.query(
                    Ticket.status,
                    func.count(Ticket.id)
                ).filter(Ticket.service_name == service_name)\
                 .group_by(Ticket.status).all()
                
                # Get priority breakdown
                priority_breakdown = db.session.query(
                    Ticket.priority,
                    func.count(Ticket.id)
                ).filter(Ticket.service_name == service_name)\
                 .group_by(Ticket.priority).all()
                
                services.append({
                    'service_name': service_name,
                    'total_tickets': count,
                    'by_status': {status.value: cnt for status, cnt in status_breakdown},
                    'by_priority': {priority.value: cnt for priority, cnt in priority_breakdown}
                })
            
            # Sort by total tickets descending
            services.sort(key=lambda x: x['total_tickets'], reverse=True)
            
            report = {
                'generated_at': datetime.utcnow().isoformat(),
                'total_services': len(services),
                'services': services
            }
            
            return report, None
            
        except Exception as e:
            logger.error(f"Error generating service report: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def generate_top_systems_report(limit=10):
        """Generate report of most affected systems"""
        try:
            # Top affected systems
            top_systems = db.session.query(
                Ticket.affected_system,
                func.count(Ticket.id).label('ticket_count')
            ).filter(Ticket.affected_system.isnot(None))\
             .group_by(Ticket.affected_system)\
             .order_by(func.count(Ticket.id).desc())\
             .limit(limit).all()
            
            systems = []
            for system, count in top_systems:
                # Get recent tickets for this system
                recent_tickets = Ticket.query.filter_by(affected_system=system)\
                    .order_by(Ticket.created_time.desc())\
                    .limit(5).all()
                
                systems.append({
                    'affected_system': system,
                    'ticket_count': count,
                    'recent_tickets': [
                        {
                            'ticket_id': t.ticket_id,
                            'priority': t.priority.value,
                            'status': t.status.value,
                            'created_time': t.created_time.isoformat()
                        } for t in recent_tickets
                    ]
                })
            
            report = {
                'generated_at': datetime.utcnow().isoformat(),
                'top_systems': systems
            }
            
            return report, None
            
        except Exception as e:
            logger.error(f"Error generating top systems report: {str(e)}")
            return None, str(e)
