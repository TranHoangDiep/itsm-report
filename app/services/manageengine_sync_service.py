"""
ManageEngine Sync Service
Synchronizes ticket data from ManageEngine database to local reporting database
"""
import logging
from datetime import datetime
from app import db
from app.models.ticket import Ticket, TicketType, Priority, Status, SLAState
from app.models.customer import Customer
from app.services.manageengine_db_service import manageengine_db_service
from flask import current_app

logger = logging.getLogger(__name__)

class ManageEngineSyncService:
    """Service to synchronize data from ManageEngine to local database"""
    
    def sync_managed_data(self, limit: int = 1000) -> dict:
        """
        Synchronize data for managed customers
        """
        managed_customers = current_app.config.get('MANAGED_CUSTOMERS', [])
        
        if not managed_customers:
            logger.warning("No managed customers configured. Skipping sync.")
            return {"status": "skipped", "message": "No managed customers in config"}
            
        logger.info(f"Starting sync for managed customers: {managed_customers}")
        
        # 1. Ensure managed customers exist in local DB
        customer_map = {}
        for cust_name in managed_customers:
            customer = Customer.query.filter_by(customer_name=cust_name).first()
            if not customer:
                customer = Customer(
                    customer_name=cust_name,
                    customer_code=cust_name[:10].upper().replace(' ', ''),
                    is_active=True
                )
                db.session.add(customer)
                db.session.flush()
            customer_map[cust_name] = customer.id
            
        # 2. Fetch records from ManageEngine
        raw_tickets, error = manageengine_db_service.get_all_requests(
            limit=limit, 
            customer_names=managed_customers
        )
        
        if error:
            return {"status": "error", "message": error}
            
        # 3. Process and Upsert Tickets
        stats = {"inserted": 0, "updated": 0, "failed": 0}
        
        for raw in raw_tickets:
            try:
                ticket_id = str(raw.get('request_id'))
                cust_name = raw.get('customer_name')
                
                if cust_name not in customer_map:
                    continue
                    
                ticket = Ticket.query.filter_by(ticket_id=ticket_id).first()
                is_new = False
                
                if not ticket:
                    ticket = Ticket(ticket_id=ticket_id)
                    is_new = True
                
                # Map values
                ticket.customer_id = customer_map[cust_name]
                ticket.subject = raw.get('subject')
                ticket.ticket_type = self._map_type(raw.get('category'))
                ticket.priority = self._map_priority(raw.get('priority'))
                ticket.service_name = raw.get('category')
                ticket.description = raw.get('subject') # DB usually doesn't store full description in WorkOrder table
                ticket.status = self._map_status(raw.get('status'))
                ticket.assigned_engineer = raw.get('technician')
                ticket.sla_state = SLAState.BREACHED_SLA if raw.get('is_overdue') else SLAState.WITHIN_SLA
                ticket.source_system = 'manageengine'
                
                # Handle dates
                created_ms = raw.get('created_time')
                if created_ms:
                    ticket.created_time = datetime.fromtimestamp(int(created_ms)/1000)
                
                if is_new:
                    db.session.add(ticket)
                    stats["inserted"] += 1
                else:
                    stats["updated"] += 1
                    
            except Exception as e:
                logger.error(f"Failed to sync ticket {raw.get('request_id')}: {str(e)}")
                stats["failed"] += 1
                
        db.session.commit()
        logger.info(f"Sync completed: {stats}")
        return {"status": "success", "stats": stats}

    def _map_type(self, category: str) -> TicketType:
        if not category: return TicketType.REQUEST
        cat = category.lower()
        if 'incident' in cat or 'issue' in cat or 'error' in cat:
            return TicketType.INCIDENT
        return TicketType.REQUEST

    def _map_priority(self, priority: str) -> Priority:
        if not priority: return Priority.MEDIUM
        p = priority.lower()
        if 'crit' in p or 'p1' in p: return Priority.CRITICAL
        if 'high' in p or 'p2' in p: return Priority.HIGH
        if 'low' in p: return Priority.LOW
        return Priority.MEDIUM

    def _map_status(self, status: str) -> Status:
        if not status: return Status.NEW
        s = status.lower()
        if 'closed' in s: return Status.CLOSED
        if 'resolved' in s: return Status.RESOLVED
        if 'hold' in s or 'wait' in s or 'pend' in s: return Status.PENDING
        return Status.IN_PROGRESS

manageengine_sync_service = ManageEngineSyncService()
