"""
Database Migration Script: Add Multi-Tenant Support
This script migrates the existing database to support multi-tenant architecture
"""
from app import create_app, db
from app.models.customer import Customer
from app.models.ticket import Ticket
from sqlalchemy import text
import os

def migrate_to_multitenant():
    """Migrate database to multi-tenant schema"""
    
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    
    with app.app_context():
        print("Starting multi-tenant migration...")
        
        # Step 1: Create default customer if not exists
        print("\n1. Creating default customer...")
        default_customer = Customer.query.filter_by(customer_code='DEFAULT').first()
        
        if not default_customer:
            default_customer = Customer(
                customer_code='DEFAULT',
                customer_name='Default Customer',
                contact_email='admin@example.com',
                is_active=True,
                notes='Default customer for existing tickets'
            )
            db.session.add(default_customer)
            db.session.commit()
            print(f"   ✓ Created default customer (ID: {default_customer.id})")
        else:
            print(f"   ✓ Default customer already exists (ID: {default_customer.id})")
        
        # Step 2: Check if customer_id column exists in tickets table
        print("\n2. Checking tickets table schema...")
        inspector = db.inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('tickets')]
        
        if 'customer_id' not in columns:
            print("   → Adding customer_id column to tickets table...")
            
            # Add customer_id column (nullable first)
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE tickets ADD COLUMN customer_id INTEGER'))
                conn.commit()
            
            print("   ✓ Added customer_id column")
            
            # Step 3: Update all existing tickets with default customer
            print("\n3. Updating existing tickets with default customer...")
            ticket_count = Ticket.query.count()
            
            if ticket_count > 0:
                with db.engine.connect() as conn:
                    conn.execute(
                        text('UPDATE tickets SET customer_id = :customer_id WHERE customer_id IS NULL'),
                        {'customer_id': default_customer.id}
                    )
                    conn.commit()
                
                print(f"   ✓ Updated {ticket_count} tickets with default customer")
            else:
                print("   ✓ No existing tickets to update")
            
            # Step 4: Create index on customer_id
            print("\n4. Creating index on customer_id...")
            try:
                with db.engine.connect() as conn:
                    conn.execute(text('CREATE INDEX IF NOT EXISTS ix_tickets_customer_id ON tickets (customer_id)'))
                    conn.commit()
                print("   ✓ Created index on customer_id")
            except Exception as e:
                print(f"   ! Index may already exist: {str(e)}")
            
        else:
            print("   ✓ customer_id column already exists")
        
        print("\n✅ Migration completed successfully!")
        print("\nNext steps:")
        print("1. Restart your Flask application")
        print("2. Create customers using: POST /api/customers/")
        print("3. Create tickets with customer_code field")

if __name__ == '__main__':
    migrate_to_multitenant()
