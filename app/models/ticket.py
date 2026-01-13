"""
Ticket Data Model
"""
from app import db
from datetime import datetime
from enum import Enum

class TicketType(str, Enum):
    INCIDENT = 'incident'
    REQUEST = 'request'
    CHANGE = 'change'

class Priority(str, Enum):
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'

class Severity(str, Enum):
    SEV1 = 'sev1'
    SEV2 = 'sev2'
    SEV3 = 'sev3'
    SEV4 = 'sev4'

class Status(str, Enum):
    NEW = 'new'
    IN_PROGRESS = 'in_progress'
    PENDING = 'pending'
    RESOLVED = 'resolved'
    CLOSED = 'closed'

class SLAState(str, Enum):
    WITHIN_SLA = 'within_sla'
    BREACHED_SLA = 'breached_sla'

class Ticket(db.Model):
    """Ticket model for storing ITSM ticket data"""
    __tablename__ = 'tickets'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Multi-tenant support
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=True, index=True)
    
    ticket_id = db.Column(db.String(100), unique=True, nullable=False, index=True)
    subject = db.Column(db.String(500), nullable=True)
    ticket_type = db.Column(db.Enum(TicketType), nullable=False)
    priority = db.Column(db.Enum(Priority), nullable=False)
    severity = db.Column(db.Enum(Severity), nullable=True)
    service_name = db.Column(db.String(200), nullable=True, index=True)
    affected_system = db.Column(db.String(200), nullable=True, index=True)
    hostname = db.Column(db.String(200), nullable=True)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.Enum(Status), nullable=False, index=True)
    created_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    assigned_group = db.Column(db.String(200), nullable=True, index=True)
    assigned_engineer = db.Column(db.String(200), nullable=True, index=True)
    sla_state = db.Column(db.Enum(SLAState), nullable=True, default=SLAState.WITHIN_SLA)
    
    # Additional metadata
    source_system = db.Column(db.String(100), nullable=True)  # e.g., 'servicenow', 'jira'
    external_url = db.Column(db.String(500), nullable=True)
    
    def __repr__(self):
        return f'<Ticket {self.ticket_id}>'
    
    def to_dict(self):
        """Convert ticket to dictionary"""
        return {
            'ticket_id': self.ticket_id,
            'subject': self.subject,
            'ticket_type': self.ticket_type.value if self.ticket_type else None,
            'priority': self.priority.value if self.priority else None,
            'severity': self.severity.value if self.severity else None,
            'service_name': self.service_name,
            'affected_system': self.affected_system,
            'hostname': self.hostname,
            'description': self.description,
            'status': self.status.value if self.status else None,
            'created_time': self.created_time.isoformat() if self.created_time else None,
            'updated_time': self.updated_time.isoformat() if self.updated_time else None,
            'assigned_group': self.assigned_group,
            'assigned_engineer': self.assigned_engineer,
            'sla_state': self.sla_state.value if self.sla_state else None,
            'source_system': self.source_system,
            'external_url': self.external_url,
            'customer_code': self.customer.customer_code if self.customer else None,
            'customer_name': self.customer.customer_name if self.customer else None,
        }
