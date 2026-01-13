"""
Statistics Service - Aggregate ticket statistics for customers and engineers
"""
from app import db
from app.models.ticket import Ticket, Status, Priority
from app.models.customer import Customer
from sqlalchemy import func, case
import logging

logger = logging.getLogger(__name__)


class StatisticsService:
    """Service for generating statistical reports"""
    
    @staticmethod
    def get_customer_overview(customer_code=None, date_from=None, date_to=None):
        """
        Get ticket statistics grouped by customer
        
        Args:
            customer_code: Optional filter for specific customer
            date_from: Optional start date filter
            date_to: Optional end date filter
            
        Returns:
            List of customer statistics with ticket counts by status and priority
        """
        try:
            # Base query joining tickets with customers
            query = db.session.query(
                Customer.id,
                Customer.customer_code,
                Customer.customer_name,
                func.count(Ticket.id).label('total_tickets'),
                
                # Count by status
                func.sum(case((Ticket.status == Status.NEW, 1), else_=0)).label('new_count'),
                func.sum(case((Ticket.status == Status.IN_PROGRESS, 1), else_=0)).label('in_progress_count'),
                func.sum(case((Ticket.status == Status.PENDING, 1), else_=0)).label('pending_count'),
                func.sum(case((Ticket.status == Status.RESOLVED, 1), else_=0)).label('resolved_count'),
                func.sum(case((Ticket.status == Status.CLOSED, 1), else_=0)).label('closed_count'),
                
                # Count by priority
                func.sum(case((Ticket.priority == Priority.CRITICAL, 1), else_=0)).label('critical_count'),
                func.sum(case((Ticket.priority == Priority.HIGH, 1), else_=0)).label('high_count'),
                func.sum(case((Ticket.priority == Priority.MEDIUM, 1), else_=0)).label('medium_count'),
                func.sum(case((Ticket.priority == Priority.LOW, 1), else_=0)).label('low_count'),
            ).outerjoin(Ticket, Customer.id == Ticket.customer_id)
            
            # Apply filters
            if customer_code:
                query = query.filter(Customer.customer_code == customer_code)
            
            if date_from:
                query = query.filter(Ticket.created_time >= date_from)
            
            if date_to:
                query = query.filter(Ticket.created_time <= date_to)
            
            # Group by customer
            query = query.group_by(Customer.id, Customer.customer_code, Customer.customer_name)
            query = query.order_by(func.count(Ticket.id).desc())
            
            results = query.all()
            
            # Format results
            customer_stats = []
            for row in results:
                total = row.total_tickets or 0
                open_count = (row.new_count or 0) + (row.in_progress_count or 0)
                
                customer_stats.append({
                    'customer_code': row.customer_code,
                    'customer_name': row.customer_name,
                    'total_tickets': total,
                    'open_tickets': open_count,
                    'status_breakdown': {
                        'new': row.new_count or 0,
                        'in_progress': row.in_progress_count or 0,
                        'pending': row.pending_count or 0,
                        'resolved': row.resolved_count or 0,
                        'closed': row.closed_count or 0,
                    },
                    'priority_breakdown': {
                        'critical': row.critical_count or 0,
                        'high': row.high_count or 0,
                        'medium': row.medium_count or 0,
                        'low': row.low_count or 0,
                    }
                })
            
            return customer_stats, None
            
        except Exception as e:
            logger.error(f"Error getting customer overview: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_engineer_overview(engineer_name=None, date_from=None, date_to=None):
        """
        Get ticket statistics grouped by assigned engineer
        
        Args:
            engineer_name: Optional filter for specific engineer
            date_from: Optional start date filter
            date_to: Optional end date filter
            
        Returns:
            List of engineer statistics with ticket counts by status and priority
        """
        try:
            # Query tickets grouped by assigned engineer
            query = db.session.query(
                Ticket.assigned_engineer,
                func.count(Ticket.id).label('total_tickets'),
                
                # Count by status
                func.sum(case((Ticket.status == Status.NEW, 1), else_=0)).label('new_count'),
                func.sum(case((Ticket.status == Status.IN_PROGRESS, 1), else_=0)).label('in_progress_count'),
                func.sum(case((Ticket.status == Status.PENDING, 1), else_=0)).label('pending_count'),
                func.sum(case((Ticket.status == Status.RESOLVED, 1), else_=0)).label('resolved_count'),
                func.sum(case((Ticket.status == Status.CLOSED, 1), else_=0)).label('closed_count'),
                
                # Count by priority
                func.sum(case((Ticket.priority == Priority.CRITICAL, 1), else_=0)).label('critical_count'),
                func.sum(case((Ticket.priority == Priority.HIGH, 1), else_=0)).label('high_count'),
                func.sum(case((Ticket.priority == Priority.MEDIUM, 1), else_=0)).label('medium_count'),
                func.sum(case((Ticket.priority == Priority.LOW, 1), else_=0)).label('low_count'),
            ).filter(Ticket.assigned_engineer.isnot(None))
            
            # Apply filters
            if engineer_name:
                query = query.filter(Ticket.assigned_engineer == engineer_name)
            
            if date_from:
                query = query.filter(Ticket.created_time >= date_from)
            
            if date_to:
                query = query.filter(Ticket.created_time <= date_to)
            
            # Group by engineer
            query = query.group_by(Ticket.assigned_engineer)
            query = query.order_by(func.count(Ticket.id).desc())
            
            results = query.all()
            
            # Format results
            engineer_stats = []
            for row in results:
                total = row.total_tickets or 0
                open_count = (row.new_count or 0) + (row.in_progress_count or 0)
                active_count = open_count + (row.pending_count or 0)
                
                engineer_stats.append({
                    'engineer_name': row.assigned_engineer,
                    'total_tickets': total,
                    'open_tickets': open_count,
                    'active_tickets': active_count,
                    'status_breakdown': {
                        'new': row.new_count or 0,
                        'in_progress': row.in_progress_count or 0,
                        'pending': row.pending_count or 0,
                        'resolved': row.resolved_count or 0,
                        'closed': row.closed_count or 0,
                    },
                    'priority_breakdown': {
                        'critical': row.critical_count or 0,
                        'high': row.high_count or 0,
                        'medium': row.medium_count or 0,
                        'low': row.low_count or 0,
                    }
                })
            
            return engineer_stats, None
            
        except Exception as e:
            logger.error(f"Error getting engineer overview: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_system_overview():
        """
        Get overall system statistics
        
        Returns:
            Dictionary with system-wide statistics
        """
        try:
            # Count customers
            total_customers = db.session.query(func.count(Customer.id)).scalar() or 0
            active_customers = db.session.query(func.count(Customer.id)).filter(
                Customer.is_active == True
            ).scalar() or 0
            
            # Count engineers (distinct assigned engineers)
            total_engineers = db.session.query(
                func.count(func.distinct(Ticket.assigned_engineer))
            ).filter(Ticket.assigned_engineer.isnot(None)).scalar() or 0
            
            # Count tickets
            total_tickets = db.session.query(func.count(Ticket.id)).scalar() or 0
            
            # Tickets by status
            status_counts = db.session.query(
                Ticket.status,
                func.count(Ticket.id)
            ).group_by(Ticket.status).all()
            
            status_breakdown = {status.value: 0 for status in Status}
            for status, count in status_counts:
                status_breakdown[status.value] = count
            
            # Calculate open tickets
            open_tickets = (
                status_breakdown.get('new', 0) + 
                status_breakdown.get('in_progress', 0)
            )
            
            # Tickets by priority
            priority_counts = db.session.query(
                Ticket.priority,
                func.count(Ticket.id)
            ).group_by(Ticket.priority).all()
            
            priority_breakdown = {priority.value: 0 for priority in Priority}
            for priority, count in priority_counts:
                priority_breakdown[priority.value] = count
            
            return {
                'total_customers': total_customers,
                'active_customers': active_customers,
                'total_engineers': total_engineers,
                'total_tickets': total_tickets,
                'open_tickets': open_tickets,
                'status_breakdown': status_breakdown,
                'priority_breakdown': priority_breakdown,
            }, None
            
        except Exception as e:
            logger.error(f"Error getting system overview: {str(e)}")
            return None, str(e)
