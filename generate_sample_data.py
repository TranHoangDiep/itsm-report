"""
Generate sample ticket data for testing multi-tenant dashboard
"""
from app import create_app, db
from app.models.customer import Customer
from app.models.ticket import Ticket, TicketType, Priority, Status, SLAState
from datetime import datetime, timedelta
import random
import os

def generate_sample_tickets():
    """Generate sample tickets for all customers"""
    
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    
    with app.app_context():
        print("Generating sample ticket data...\n")
        
        # Get all customers
        customers = Customer.query.all()
        
        if not customers:
            print("❌ No customers found! Run init_db.py first.")
            return
        
        # Sample data
        services = [
            "Email Service", "VPN Access", "Network Infrastructure", 
            "Database Server", "Web Application", "File Server",
            "Backup System", "Monitoring System", "Active Directory"
        ]
        
        systems = [
            "Production", "Staging", "Development", "DR Site",
            "Office Network", "Data Center", "Cloud Infrastructure"
        ]
        
        descriptions = [
            "Service is down and not responding",
            "Users unable to access the system",
            "Performance degradation reported",
            "Request for new user access",
            "Password reset required",
            "Configuration change needed",
            "System maintenance required",
            "Security patch installation",
            "Backup failure detected",
            "Monitoring alert triggered"
        ]
        
        engineers = [
            "Nguyen Van A", "Tran Thi B", "Le Van C", 
            "Pham Thi D", "Hoang Van E", "Vo Thi F"
        ]
        
        groups = [
            "Network Team", "System Team", "Application Team",
            "Security Team", "Database Team", "Support Team"
        ]
        
        ticket_count = 0
        
        for customer in customers:
            # Generate 10-20 tickets per customer
            num_tickets = random.randint(10, 20)
            
            print(f"📊 Generating {num_tickets} tickets for {customer.customer_name}...")
            
            for i in range(num_tickets):
                # Random ticket properties
                ticket_type = random.choice(list(TicketType))
                priority = random.choice(list(Priority))
                status = random.choice(list(Status))
                
                # Create ticket
                created_time = datetime.utcnow() - timedelta(
                    days=random.randint(0, 30),
                    hours=random.randint(0, 23)
                )
                
                ticket = Ticket(
                    customer_id=customer.id,
                    ticket_id=f"{customer.customer_code}-{ticket_type.value.upper()[:3]}-{i+1:04d}",
                    ticket_type=ticket_type,
                    priority=priority,
                    status=status,
                    service_name=random.choice(services),
                    affected_system=random.choice(systems),
                    description=random.choice(descriptions),
                    created_time=created_time,
                    updated_time=created_time + timedelta(hours=random.randint(1, 48)),
                    assigned_group=random.choice(groups),
                    assigned_engineer=random.choice(engineers) if random.random() > 0.2 else None,
                    sla_state=random.choice(list(SLAState)),
                    source_system="ManageEngine"
                )
                
                db.session.add(ticket)
                ticket_count += 1
            
            db.session.commit()
            print(f"   ✓ Created {num_tickets} tickets for {customer.customer_code}")
        
        print(f"\n✅ Successfully generated {ticket_count} sample tickets!")
        print("\n📈 Summary by customer:")
        
        for customer in customers:
            count = customer.tickets.count()
            open_count = customer.tickets.filter(
                Ticket.status.in_([Status.NEW, Status.IN_PROGRESS, Status.PENDING])
            ).count()
            print(f"   • {customer.customer_code:10s} - Total: {count:3d} | Open: {open_count:3d}")

if __name__ == '__main__':
    generate_sample_tickets()
