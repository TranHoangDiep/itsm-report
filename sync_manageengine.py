"""
Example script to sync tickets from ManageEngine to database
"""
from app import create_app, db
from app.services.manageengine_client import create_itsm_client_extended
from app.services.ticket_service import TicketService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def sync_manageengine_tickets():
    """
    Sync tickets from ManageEngine ServiceDesk Plus to local database
    """
    # Create Flask app context
    app = create_app()
    
    with app.app_context():
        try:
            # Step 1: Create ManageEngine client
            logger.info("Creating ManageEngine client...")
            client = create_itsm_client_extended(
                platform='manageengine',
                api_url='http://your-sdp-server:8080',  # Change to your ManageEngine URL
                api_token='YOUR_API_KEY',                # Change to your API key
                auth_type='token'
            )
            
            # Step 2: Fetch tickets from ManageEngine
            logger.info("Fetching tickets from ManageEngine...")
            filters = {
                'limit': 100,
                'status': 'Open',  # Optional: filter by status
                # 'priority': 'High',  # Optional: filter by priority
                # 'created_after': '2026-01-01'  # Optional: filter by date
            }
            
            tickets, error = client.sync_tickets(filters=filters)
            
            if error:
                logger.error(f"Error syncing tickets: {error}")
                return
            
            logger.info(f"Fetched {len(tickets)} tickets from ManageEngine")
            
            # Step 3: Save tickets to database
            success_count = 0
            error_count = 0
            
            for ticket_data in tickets:
                try:
                    # Check if ticket already exists
                    existing_ticket, _ = TicketService.get_ticket(ticket_data['ticket_id'])
                    
                    if existing_ticket:
                        # Update existing ticket
                        ticket, error = TicketService.update_ticket(
                            ticket_data['ticket_id'],
                            ticket_data
                        )
                        if not error:
                            logger.info(f"Updated ticket: {ticket_data['ticket_id']}")
                            success_count += 1
                        else:
                            logger.error(f"Error updating {ticket_data['ticket_id']}: {error}")
                            error_count += 1
                    else:
                        # Create new ticket
                        ticket, error = TicketService.create_ticket(ticket_data)
                        if not error:
                            logger.info(f"Created ticket: {ticket_data['ticket_id']}")
                            success_count += 1
                        else:
                            logger.error(f"Error creating {ticket_data['ticket_id']}: {error}")
                            error_count += 1
                
                except Exception as e:
                    logger.error(f"Error processing ticket: {str(e)}")
                    error_count += 1
            
            # Step 4: Summary
            logger.info("=" * 60)
            logger.info(f"Sync completed!")
            logger.info(f"  Total fetched: {len(tickets)}")
            logger.info(f"  Successfully saved: {success_count}")
            logger.info(f"  Errors: {error_count}")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"Fatal error during sync: {str(e)}")
            raise

if __name__ == '__main__':
    sync_manageengine_tickets()
