"""
Customer Service Layer
"""
from app import db
from app.models.customer import Customer
from sqlalchemy.exc import IntegrityError
import logging

logger = logging.getLogger(__name__)

class CustomerService:
    """Service layer for customer operations"""
    
    @staticmethod
    def create_customer(data):
        """
        Create a new customer
        
        Args:
            data: Dictionary containing customer data
            
        Returns:
            Tuple of (customer, error)
        """
        try:
            # Validate required fields
            if 'customer_code' not in data or not data['customer_code']:
                return None, 'customer_code is required'
            if 'customer_name' not in data or not data['customer_name']:
                return None, 'customer_name is required'
            
            # Check if customer code already exists
            existing = Customer.query.filter_by(customer_code=data['customer_code']).first()
            if existing:
                return None, f"Customer with code '{data['customer_code']}' already exists"
            
            # Create customer
            customer = Customer(
                customer_code=data['customer_code'].upper(),
                customer_name=data['customer_name'],
                contact_email=data.get('contact_email'),
                contact_phone=data.get('contact_phone'),
                is_active=data.get('is_active', True),
                notes=data.get('notes')
            )
            
            db.session.add(customer)
            db.session.commit()
            
            logger.info(f"Created customer: {customer.customer_code}")
            return customer, None
            
        except IntegrityError as e:
            db.session.rollback()
            logger.error(f"Database integrity error creating customer: {str(e)}")
            return None, 'Customer with this code already exists'
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating customer: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_customer(customer_code):
        """
        Get customer by code
        
        Args:
            customer_code: Customer code
            
        Returns:
            Tuple of (customer, error)
        """
        try:
            customer = Customer.query.filter_by(customer_code=customer_code.upper()).first()
            if not customer:
                return None, f"Customer '{customer_code}' not found"
            return customer, None
        except Exception as e:
            logger.error(f"Error getting customer {customer_code}: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_customer_by_id(customer_id):
        """
        Get customer by ID
        
        Args:
            customer_id: Customer ID
            
        Returns:
            Tuple of (customer, error)
        """
        try:
            customer = Customer.query.get(customer_id)
            if not customer:
                return None, f"Customer with ID {customer_id} not found"
            return customer, None
        except Exception as e:
            logger.error(f"Error getting customer by ID {customer_id}: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def list_customers(filters=None, include_inactive=False):
        """
        List all customers with optional filters
        
        Args:
            filters: Optional dictionary of filters
            include_inactive: Include inactive customers
            
        Returns:
            Tuple of (customers, error)
        """
        try:
            query = Customer.query
            
            # Filter by active status
            if not include_inactive:
                query = query.filter_by(is_active=True)
            
            # Apply additional filters if provided
            if filters:
                if 'customer_code' in filters:
                    query = query.filter(Customer.customer_code.ilike(f"%{filters['customer_code']}%"))
                if 'customer_name' in filters:
                    query = query.filter(Customer.customer_name.ilike(f"%{filters['customer_name']}%"))
            
            # Order by customer code
            customers = query.order_by(Customer.customer_code).all()
            return customers, None
            
        except Exception as e:
            logger.error(f"Error listing customers: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def update_customer(customer_code, data):
        """
        Update customer information
        
        Args:
            customer_code: Customer code
            data: Dictionary containing updated data
            
        Returns:
            Tuple of (customer, error)
        """
        try:
            customer, error = CustomerService.get_customer(customer_code)
            if error:
                return None, error
            
            # Update fields
            if 'customer_name' in data:
                customer.customer_name = data['customer_name']
            if 'contact_email' in data:
                customer.contact_email = data['contact_email']
            if 'contact_phone' in data:
                customer.contact_phone = data['contact_phone']
            if 'is_active' in data:
                customer.is_active = data['is_active']
            if 'notes' in data:
                customer.notes = data['notes']
            
            db.session.commit()
            
            logger.info(f"Updated customer: {customer.customer_code}")
            return customer, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating customer {customer_code}: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def delete_customer(customer_code):
        """
        Delete a customer (soft delete by setting is_active=False)
        
        Args:
            customer_code: Customer code
            
        Returns:
            Tuple of (success, error)
        """
        try:
            customer, error = CustomerService.get_customer(customer_code)
            if error:
                return False, error
            
            # Check if customer has tickets
            ticket_count = customer.tickets.count()
            if ticket_count > 0:
                return False, f"Cannot delete customer with {ticket_count} tickets. Deactivate instead."
            
            # Soft delete
            customer.is_active = False
            db.session.commit()
            
            logger.info(f"Deactivated customer: {customer.customer_code}")
            return True, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error deleting customer {customer_code}: {str(e)}")
            return False, str(e)
    
    @staticmethod
    def get_customer_stats(customer_code):
        """
        Get statistics for a customer
        
        Args:
            customer_code: Customer code
            
        Returns:
            Tuple of (stats, error)
        """
        try:
            customer, error = CustomerService.get_customer(customer_code)
            if error:
                return None, error
            
            from app.models.ticket import Status, Priority, SLAState
            
            total_tickets = customer.tickets.count()
            open_tickets = customer.tickets.filter(
                db.or_(
                    db.text("status = 'new'"),
                    db.text("status = 'in_progress'"),
                    db.text("status = 'pending'")
                )
            ).count()
            closed_tickets = customer.tickets.filter_by(status=Status.CLOSED).count()
            
            # SLA stats
            within_sla = customer.tickets.filter_by(sla_state=SLAState.WITHIN_SLA).count()
            breached_sla = customer.tickets.filter_by(sla_state=SLAState.BREACHED_SLA).count()
            
            stats = {
                'customer_code': customer.customer_code,
                'customer_name': customer.customer_name,
                'total_tickets': total_tickets,
                'open_tickets': open_tickets,
                'closed_tickets': closed_tickets,
                'within_sla': within_sla,
                'breached_sla': breached_sla,
                'sla_compliance': round((within_sla / total_tickets * 100), 2) if total_tickets > 0 else 0
            }
            
            return stats, None
            
        except Exception as e:
            logger.error(f"Error getting customer stats for {customer_code}: {str(e)}")
            return None, str(e)
