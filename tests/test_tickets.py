"""
Sample test file for ticket operations
"""
import pytest
from app import create_app, db
from app.models.ticket import Ticket, TicketType, Priority, Status
from app.services.ticket_service import TicketService

@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()

def test_create_ticket(app):
    """Test ticket creation"""
    with app.app_context():
        ticket_data = {
            'ticket_id': 'TEST001',
            'ticket_type': TicketType.INCIDENT,
            'priority': Priority.HIGH,
            'status': Status.NEW,
            'description': 'Test ticket'
        }
        
        ticket, error = TicketService.create_ticket(ticket_data)
        
        assert error is None
        assert ticket is not None
        assert ticket.ticket_id == 'TEST001'

def test_get_ticket(app):
    """Test getting a ticket"""
    with app.app_context():
        # Create ticket first
        ticket_data = {
            'ticket_id': 'TEST002',
            'ticket_type': TicketType.INCIDENT,
            'priority': Priority.MEDIUM,
            'status': Status.NEW
        }
        TicketService.create_ticket(ticket_data)
        
        # Get ticket
        ticket, error = TicketService.get_ticket('TEST002')
        
        assert error is None
        assert ticket.ticket_id == 'TEST002'

def test_api_create_ticket(client):
    """Test ticket creation via API"""
    response = client.post('/api/tickets', json={
        'ticket_id': 'API001',
        'ticket_type': 'incident',
        'priority': 'high',
        'status': 'new',
        'description': 'API test ticket'
    })
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['ticket_id'] == 'API001'

def test_api_list_tickets(client):
    """Test listing tickets via API"""
    # Create some tickets first
    for i in range(3):
        client.post('/api/tickets', json={
            'ticket_id': f'LIST{i:03d}',
            'ticket_type': 'incident',
            'priority': 'medium',
            'status': 'new'
        })
    
    # List tickets
    response = client.get('/api/tickets')
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'tickets' in data
    assert len(data['tickets']) >= 3
