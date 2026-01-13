"""
Ticket Service - Business logic for ticket processing
"""
from app import db
from app.models.ticket import Ticket, Status, SLAState
from app.services.customer_service import CustomerService
from datetime import datetime, timedelta
from sqlalchemy import func
import logging

logger = logging.getLogger(__name__)

class TicketService:
    """Service class for ticket operations"""
    
    @staticmethod
    def create_ticket(ticket_data):
        """Create a new ticket"""
        try:
            # Validate customer if customer_code provided
            if 'customer_code' in ticket_data:
                customer, error = CustomerService.get_customer(ticket_data['customer_code'])
                if error:
                    return None, f"Invalid customer: {error}"
                ticket_data['customer_id'] = customer.id
                del ticket_data['customer_code']  # Remove customer_code, use customer_id
            
            # Check if ticket already exists
            existing_ticket = Ticket.query.filter_by(ticket_id=ticket_data['ticket_id']).first()
            if existing_ticket:
                logger.warning(f"Ticket {ticket_data['ticket_id']} already exists")
                return None, "Ticket already exists"
            
            # Create new ticket
            ticket = Ticket(**ticket_data)
            
            # Calculate SLA state
            ticket.sla_state = TicketService._calculate_sla_state(ticket)
            
            db.session.add(ticket)
            db.session.commit()
            
            logger.info(f"Created ticket {ticket.ticket_id}")
            return ticket, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating ticket: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def update_ticket(ticket_id, update_data):
        """Update an existing ticket"""
        try:
            ticket = Ticket.query.filter_by(ticket_id=ticket_id).first()
            if not ticket:
                return None, "Ticket not found"
            
            # Update fields
            for key, value in update_data.items():
                if hasattr(ticket, key):
                    setattr(ticket, key, value)
            
            # Recalculate SLA state
            ticket.sla_state = TicketService._calculate_sla_state(ticket)
            ticket.updated_time = datetime.utcnow()
            
            db.session.commit()
            
            logger.info(f"Updated ticket {ticket_id}")
            return ticket, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating ticket {ticket_id}: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_ticket(ticket_id):
        """Get a single ticket by ID"""
        try:
            ticket = Ticket.query.filter_by(ticket_id=ticket_id).first()
            if not ticket:
                return None, "Ticket not found"
            return ticket, None
        except Exception as e:
            logger.error(f"Error getting ticket {ticket_id}: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def query_tickets(filters=None, page=1, per_page=50):
        """Query tickets with filters and pagination"""
        try:
            query = Ticket.query
            
            if filters:
                # Customer filter (multi-tenant support)
                if 'customer_code' in filters:
                    customer, error = CustomerService.get_customer(filters['customer_code'])
                    if error:
                        return None, f"Invalid customer: {error}"
                    query = query.filter(Ticket.customer_id == customer.id)
                elif 'customer_id' in filters:
                    query = query.filter(Ticket.customer_id == filters['customer_id'])
                
                # Apply filters
                if 'status' in filters:
                    query = query.filter(Ticket.status == filters['status'])
                if 'priority' in filters:
                    query = query.filter(Ticket.priority == filters['priority'])
                if 'service_name' in filters:
                    query = query.filter(Ticket.service_name == filters['service_name'])
                if 'assigned_group' in filters:
                    query = query.filter(Ticket.assigned_group == filters['assigned_group'])
                if 'assigned_engineer' in filters:
                    query = query.filter(Ticket.assigned_engineer == filters['assigned_engineer'])
                if 'sla_state' in filters:
                    query = query.filter(Ticket.sla_state == filters['sla_state'])
                
                # Date range filters
                if 'created_after' in filters:
                    query = query.filter(Ticket.created_time >= filters['created_after'])
                if 'created_before' in filters:
                    query = query.filter(Ticket.created_time <= filters['created_before'])
            
            # Order by created_time descending
            query = query.order_by(Ticket.created_time.desc())
            
            # Paginate
            pagination = query.paginate(page=page, per_page=per_page, error_out=False)
            
            return {
                'tickets': pagination.items,
                'total': pagination.total,
                'page': page,
                'per_page': per_page,
                'pages': pagination.pages
            }, None
            
        except Exception as e:
            logger.error(f"Error querying tickets: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def _calculate_sla_state(ticket):
        """Calculate SLA state based on ticket properties"""
        # Simple SLA calculation logic
        # In production, this would be more complex based on SLA policies
        
        if ticket.status in [Status.RESOLVED, Status.CLOSED]:
            return SLAState.WITHIN_SLA
        
        # Calculate time since creation
        time_elapsed = datetime.utcnow() - ticket.created_time
        
        # SLA thresholds (example)
        sla_thresholds = {
            'critical': timedelta(hours=4),
            'high': timedelta(hours=8),
            'medium': timedelta(hours=24),
            'low': timedelta(hours=48)
        }
        
        threshold = sla_thresholds.get(ticket.priority.value, timedelta(hours=24))
        
        if time_elapsed > threshold:
            return SLAState.BREACHED_SLA
        else:
            return SLAState.WITHIN_SLA
    
    @staticmethod
    def get_ticket_counts_by_status(customer_code=None):
        """Get ticket counts grouped by status"""
        try:
            query = db.session.query(
                Ticket.status,
                func.count(Ticket.id)
            )
            
            # Filter by customer if provided
            if customer_code:
                customer, error = CustomerService.get_customer(customer_code)
                if error:
                    return None, f"Invalid customer: {error}"
                query = query.filter(Ticket.customer_id == customer.id)
            
            counts = query.group_by(Ticket.status).all()
            
            return {status.value: count for status, count in counts}, None
        except Exception as e:
            logger.error(f"Error getting ticket counts by status: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_ticket_counts_by_priority(customer_code=None):
        """Get ticket counts grouped by priority"""
        try:
            query = db.session.query(
                Ticket.priority,
                func.count(Ticket.id)
            )
            
            # Filter by customer if provided
            if customer_code:
                customer, error = CustomerService.get_customer(customer_code)
                if error:
                    return None, f"Invalid customer: {error}"
                query = query.filter(Ticket.customer_id == customer.id)
            
            counts = query.group_by(Ticket.priority).all()
            
            return {priority.value: count for priority, count in counts}, None
        except Exception as e:
            logger.error(f"Error getting ticket counts by priority: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_sla_compliance_rate(customer_code=None):
        """Calculate SLA compliance rate"""
        try:
            query = Ticket.query
            
            # Filter by customer if provided
            if customer_code:
                customer, error = CustomerService.get_customer(customer_code)
                if error:
                    return None, f"Invalid customer: {error}"
                query = query.filter(Ticket.customer_id == customer.id)
            
            total = query.count()
            if total == 0:
                return {'compliance_rate': 100.0, 'total_tickets': 0}, None
            
            within_sla = query.filter_by(sla_state=SLAState.WITHIN_SLA).count()
            compliance_rate = (within_sla / total) * 100
            
            return {
                'compliance_rate': round(compliance_rate, 2),
                'total_tickets': total,
                'within_sla': within_sla,
                'breached_sla': total - within_sla
            }, None
        except Exception as e:
            logger.error(f"Error calculating SLA compliance: {str(e)}")
            return None, str(e)
