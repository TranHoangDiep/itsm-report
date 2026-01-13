"""
Initialize database with multi-tenant support
"""
from app import create_app, db
from app.models.customer import Customer
import os

def init_database():
    """Initialize fresh database"""
    
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    
    with app.app_context():
        print("Initializing database...")
        
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()
        
        print("✓ Created all tables")
        
        # Create default customer
        default_customer = Customer(
            customer_code='DEFAULT',
            customer_name='Default Customer',
            contact_email='admin@example.com',
            is_active=True,
            notes='Default customer for system'
        )
        db.session.add(default_customer)
        
        # Create sample customers
        acme = Customer(
            customer_code='ACME',
            customer_name='ACME Corporation',
            contact_email='admin@acme.com',
            is_active=True
        )
        db.session.add(acme)
        
        techco = Customer(
            customer_code='TECHCO',
            customer_name='TechCo Solutions',
            contact_email='support@techco.com',
            is_active=True
        )
        db.session.add(techco)
        
        db.session.commit()
        
        print("✓ Created sample customers: DEFAULT, ACME, TECHCO")
        print("\n✅ Database initialized successfully!")

if __name__ == '__main__':
    init_database()
