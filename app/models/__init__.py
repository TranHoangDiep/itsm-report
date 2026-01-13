"""
Models package initialization
"""
from app.models.ticket import Ticket, TicketType, Priority, Severity, Status, SLAState
from app.models.customer import Customer
from app.models.ticket import Ticket, TicketType, Priority, Severity, Status, SLAState
from app.models.customer import Customer

__all__ = ['Ticket', 'TicketType', 'Priority', 'Severity', 'Status', 'SLAState', 'Customer']
