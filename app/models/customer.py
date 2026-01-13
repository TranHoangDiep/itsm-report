"""
Customer/Tenant Data Model
"""
from app import db
from datetime import datetime

class Customer(db.Model):
    """Customer model for multi-tenant support"""
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    customer_name = db.Column(db.String(200), nullable=False)
    contact_email = db.Column(db.String(200), nullable=True)
    contact_phone = db.Column(db.String(50), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Metadata
    notes = db.Column(db.Text, nullable=True)
    
    # Relationship to tickets
    tickets = db.relationship('Ticket', backref='customer', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Customer {self.customer_code}: {self.customer_name}>'
    
    def to_dict(self):
        """Convert customer to dictionary""" 
        return {
            'id': self.id,
            'customer_code': self.customer_code,
            'customer_name': self.customer_name,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'notes': self.notes,
            'ticket_count': self.tickets.count() if self.tickets else 0
        }
    
    def to_summary(self):
        """Convert customer to summary dictionary (lighter weight)"""
        return {
            'customer_code': self.customer_code,
            'customer_name': self.customer_name,
            'is_active': self.is_active
        }
